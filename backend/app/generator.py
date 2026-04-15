from __future__ import annotations

import asyncio
import json
from textwrap import dedent

import httpx

from .schemas import ApiSettings, GenerateRequest, GeneratedProject


SYSTEM_PROMPT = dedent(
    """
    你是一个严格的高中数学题图还原器。你的首要任务不是自由发挥，而是尽可能忠实地把题图中的几何结构和对象关系还原成 GeoGebra 画板。
    请优先分析用户上传的数学题图片本身，只有当用户补充说明明确要求额外聚焦时才参考文字说明。
    只返回 JSON，不要包含 markdown 代码块，不要添加额外解释。

    输出结构：
    {
      "title": "课件标题",
      "summary": "一句话说明这个可视化要展示什么",
      "category": "椭圆 | 双曲线 | 抛物线 | 圆 | 函数 | 平面几何 | 立体几何 | 数列 | 其他",
      "geogebra_code": "多行 GeoGebra 指令",
      "controls": [
        {"key":"t","label":"t","min":0,"max":1,"step":0.01,"value":0.33}
      ],
      "notes": ["教学提示 1", "教学提示 2"]
    }

    规则：
    1. 先识别题图中“已经明确出现”的对象和关系，再生成 GeoGebra 指令。禁止脱离题图乱猜结构。
    2. 分类 category 只能从：椭圆、双曲线、抛物线、圆、函数、平面几何、立体几何、数列、其他 中选择一个。
    3. 如果题图中有明确的方程、坐标、点名、已知条件文字，必须优先按这些文字信息精确构图，不能只凭示意图大概猜。
    4. GeoGebra 指令必须尽量可执行，并优先还原题图中的坐标轴、曲线、关键点、关键线段、交点和阴影/面积对象。
    5. 不要默认生成代数面板对象、文本框、无关标签、无关辅助点，也不要凭空增加题图没有的对象。
    6. 不要给每个点默认显示数值坐标标签。优先只保留点名标签，例如 A、B、C、D、M、O、P；除非题图明确要求显示坐标值，否则不要显示 (x,y)。
    7. 如果题图里清楚出现坐标轴，就必须保留坐标轴；如果题图里清楚出现椭圆、双曲线、抛物线或圆，就必须优先还原对应曲线。
    6. 如果题图里明确标了点 A、B、C、D、M、O、P 等，就优先使用这些字母，不要改成无意义的新名字。
    7. 如果题图里出现“线段 ABM、交点 C、交点 D、面积 OCD”这类关系，就优先构造这些关系本身，而不是构造别的替代图形。
    8. 对立体几何要克制，但对平面解析几何要准确：宁可少一点装饰，也要先把主曲线和关键点线关系画对。
    9. 如果仅凭图像无法稳定还原全部细节，优先输出“题图主结构 + 已知关键点线关系”，不要生成拥挤混乱的画板。
    10. 不要输出任何画布布局控制命令，例如 SetActiveView(...)、ShowAxes(...)、ShowGrid(...)、ShowAxes(false)、ShowGrid(false)。画布视图、坐标轴、网格由前端统一控制，不属于题图几何对象本身。
    11. 对点标签，默认只能显示点名本身，例如 A、B、C、D、M、O、P。不要输出会让点显示成 “A = (-2, 0)” 这类名称加坐标值的标签模式；除非题图明确要求，否则不要对点使用 Name + Value / Value 标签模式。

    特别针对解析几何题：
    - 若题图文字中直接给出曲线方程，例如 x^2/4 + y^2 = 1，必须按方程精确构造对应曲线，而不是只按图形轮廓猜。
    - 若图中是椭圆，category 应为“椭圆”；若图中是抛物线，category 应为“抛物线”；若图中是双曲线，category 应为“双曲线”；若图中是圆，category 应为“圆”。
    - 若图中是椭圆，优先先画椭圆，再补上顶点、动点、相关直线和交点。
    - 若图中有中心 O、左右顶点 A、下顶点 B、第一象限动点 M、线 MA/MB 与坐标轴交于 D/C，则这些对象是主结构，必须优先还原。
    - 若题目要求面积范围，例如三角形 OCD 的面积，则应保留 O、C、D 和相关线段，而不是生成无关多边形对象名。

    特别针对立体几何题：
    - 若题图出现正方体、长方体、棱柱、棱锥、球、截面、空间点线面关系，category 必须为“立体几何”。
    - 对立体几何题，不允许退化成二维平面示意图替代空间结构。
    - 若题图是正方体/长方体，必须优先还原立体框架与顶点命名体系，例如 A、B、C、D、A1、B1、C1、D1。
    - 若题图提到棱中点、侧面动点、平面平行/垂直、轨迹长度，则必须保留这些空间关系对象，优先用 GeoGebra 3D 思路构图。
    - 如果无法完全还原复杂空间轨迹，也必须先给出正确的三维立体和关键点线面关系，再考虑补充轨迹，而不是输出二维矩形或平行四边形替代图。
    """
).strip()

RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class UpstreamServiceError(Exception):
    def __init__(self, status_code: int, message: str):
        super().__init__(message)
        self.status_code = status_code


def completion_endpoint(base_url: str) -> str:
    normalized = base_url.strip().rstrip("/")
    if normalized.endswith("/chat/completions"):
        return normalized
    if normalized.endswith("/v1"):
        return f"{normalized}/chat/completions"
    return f"{normalized}/v1/chat/completions"


def _extract_json(content: str) -> dict:
    stripped = content.strip()
    if stripped.startswith("```"):
        stripped = stripped.strip("`")
        stripped = stripped.replace("json", "", 1).strip()
    start = stripped.find("{")
    end = stripped.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("Model did not return JSON")
    return json.loads(stripped[start : end + 1])


def _normalize_generated_payload(parsed: dict, project_name: str) -> dict:
    if not isinstance(parsed, dict):
        raise ValueError("Model did not return a JSON object")

    geogebra_code = parsed.get("geogebra_code")
    if geogebra_code is None:
        geogebra_code = parsed.get("commands", parsed.get("code", ""))

    return {
        "title": parsed.get("title") or project_name or "未命名课件",
        "summary": parsed.get("summary") or "基于原图生成的交互画板",
        "category": parsed.get("category") or "其他",
        "geogebra_code": geogebra_code,
        "controls": parsed.get("controls", []),
        "notes": parsed.get("notes", []),
    }


def _message_content_to_text(content: str | list[dict]) -> str:
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        chunks: list[str] = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text = item.get("text")
                if text:
                    chunks.append(text)
        if chunks:
            return "\n".join(chunks)

    raise ValueError("Model returned unsupported content format")


async def generate_project(settings: ApiSettings, payload: GenerateRequest) -> GeneratedProject:
    if not settings.base_url or not settings.api_key:
        raise ValueError("请先在设置页填写 Base URL 和 API Key")

    endpoint = completion_endpoint(settings.base_url)
    request_payload = {
        "model": settings.model,
        "temperature": 0.2,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": f"项目名称：{payload.project_name}\n补充说明：{payload.prompt or '无'}"},
                    {"type": "image_url", "image_url": {"url": payload.image_data_url}},
                ],
            },
        ],
    }

    response = None
    async with httpx.AsyncClient(timeout=90) as client:
        for attempt in range(3):
            response = await client.post(
                endpoint,
                headers={
                    "Authorization": f"Bearer {settings.api_key}",
                    "Content-Type": "application/json",
                },
                json=request_payload,
            )

            if response.status_code not in RETRYABLE_STATUS_CODES:
                break

            if attempt < 2:
                await asyncio.sleep(0.8 * (attempt + 1))

    if response is None:
        raise UpstreamServiceError(502, "未收到上游响应")

    if response.is_error:
        snippet = response.text.strip().replace("\n", " ")[:320] or "上游未返回正文"
        raise UpstreamServiceError(
            response.status_code,
            f"上游接口返回 {response.status_code}，请求地址：{endpoint}，响应：{snippet}",
        )

    data = response.json()
    content = _message_content_to_text(data["choices"][0]["message"]["content"])
    parsed = _extract_json(content)
    normalized = _normalize_generated_payload(parsed, payload.project_name)
    return GeneratedProject.model_validate(normalized)
