from __future__ import annotations

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .generator import UpstreamServiceError, generate_project
from .schemas import ApiSettings, ExportPayload, ExportRequest, GenerateRequest, GeneratedProject
from .storage import load_settings, save_settings

app = FastAPI(title="MathMover Open Clone API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/settings", response_model=ApiSettings)
def get_settings() -> ApiSettings:
    return load_settings()


@app.put("/api/settings", response_model=ApiSettings)
def put_settings(settings: ApiSettings) -> ApiSettings:
    return save_settings(settings)


@app.post("/api/generate", response_model=GeneratedProject)
async def post_generate(payload: GenerateRequest) -> GeneratedProject:
    try:
        return await generate_project(load_settings(), payload)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except UpstreamServiceError as exc:
        raise HTTPException(status_code=exc.status_code, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"生成失败：{exc}") from exc


def build_html_export(payload: ExportRequest) -> str:
    code_lines = payload.generation.geogebra_code.replace("<", "&lt;").replace(">", "&gt;")
    notes = "".join(f"<li>{note}</li>" for note in payload.generation.notes)
    command_lines = [f"{control.key}={control.value}" for control in payload.generation.controls]
    command_lines.extend(payload.generation.geogebra_code.splitlines())
    width = 720
    height = 560
    x_min = -8
    x_max = 8
    target_ratio = width / height
    x_span = x_max - x_min
    y_span = x_span / target_ratio
    y_center = 0
    y_min = y_center - y_span / 2
    y_max = y_center + y_span / 2
    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{payload.project_name}</title>
  <script src="https://www.geogebra.org/apps/deployggb.js"></script>
  <style>
    body {{ font-family: 'PingFang SC', 'Microsoft YaHei', sans-serif; margin: 0; background: #f7f6ef; color: #1e1d1c; }}
    .page {{ max-width: 1100px; margin: 0 auto; padding: 40px 24px 80px; }}
    .hero {{ display: grid; gap: 24px; grid-template-columns: 1.3fr 1fr; align-items: start; }}
    .card {{ background: white; border: 1px solid #e9e5d8; border-radius: 24px; padding: 24px; box-shadow: 0 14px 30px rgba(23, 28, 22, 0.07); }}
    #ggb-element {{ min-height: 560px; }}
    pre {{ white-space: pre-wrap; font-size: 13px; line-height: 1.55; }}
  </style>
</head>
<body>
  <div class="page">
    <div class="hero">
      <div class="card">
        <h1>{payload.generation.title}</h1>
        <p>{payload.generation.summary}</p>
        <div id="ggb-element"></div>
      </div>
      <div class="card">
        <h2>教学提示</h2>
        <ul>{notes}</ul>
        <h2>GeoGebra 指令</h2>
        <pre>{code_lines}</pre>
      </div>
    </div>
  </div>
  <script>
    const commands = {command_lines!r};
    const params = {{
      appName: "classic",
      width: {width},
      height: {height},
      showToolBar: false,
      showAlgebraInput: false,
      showAlgebraView: false,
      showMenuBar: false,
      showResetIcon: false,
      enableShiftDragZoom: true,
      enableRightClick: false,
      appletOnLoad(api) {{
        api.setErrorDialogsActive(false);
        api.newConstruction();
        api.setGridVisible(true);
        api.setAxesVisible(true, true);
        api.setCoordSystem({x_min}, {x_max}, {y_min}, {y_max});
        commands.forEach((cmd) => cmd && api.evalCommand(cmd));
      }}
    }};
    const applet = new GGBApplet(params, true);
    window.addEventListener("load", () => {{
      applet.inject("ggb-element");
    }});
  </script>
</body>
</html>"""


@app.post("/api/export/html", response_model=ExportPayload)
def export_html(payload: ExportRequest) -> ExportPayload:
    return ExportPayload(
        filename=f"{payload.project_name or 'mathmover-project'}.html",
        content=build_html_export(payload),
        mime_type="text/html",
    )


@app.post("/api/export/geogebra", response_model=ExportPayload)
def export_geogebra(payload: ExportRequest) -> ExportPayload:
    source_name = (payload.source_image_name or "").strip()
    if source_name:
        stem = source_name.rsplit("/", 1)[-1].rsplit("\\", 1)[-1]
        if "." in stem:
            stem = stem.rsplit(".", 1)[0]
        filename = f"{stem or payload.project_name or 'mathmover-project'}.ggb"
    else:
        filename = f"{payload.project_name or 'mathmover-project'}.ggb"

    return ExportPayload(
        filename=filename,
        content=payload.generation.geogebra_code,
        mime_type="application/vnd.geogebra.file",
    )
