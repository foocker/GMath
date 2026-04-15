from __future__ import annotations

import asyncio

import httpx

from app.generator import UpstreamServiceError, completion_endpoint, generate_project
from app.schemas import ApiSettings, GenerateRequest


class MockResponse:
    def __init__(self, status_code: int, payload: dict | None = None, text: str = ""):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = text

    @property
    def is_error(self) -> bool:
        return self.status_code >= 400

    def json(self) -> dict:
        return self._payload


class MockAsyncClient:
    responses: list[MockResponse] = []

    def __init__(self, *args, **kwargs):
        self._index = 0

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc, tb):
        return None

    async def post(self, *args, **kwargs):
        response = self.responses[self._index]
        self._index += 1
        return response


async def no_sleep(*args, **kwargs):
    return None


def test_completion_endpoint_normalization() -> None:
    assert completion_endpoint("https://example.com/v1") == "https://example.com/v1/chat/completions"
    assert completion_endpoint("https://example.com/chat/completions") == "https://example.com/chat/completions"


def test_generate_project_retries_503_then_succeeds(monkeypatch) -> None:
    MockAsyncClient.responses = [
      MockResponse(503, text="service unavailable"),
      MockResponse(
          200,
          payload={
              "choices": [
                  {
                      "message": {
                          "content": '{"title":"测试","summary":"成功","category":"平面几何","geogebra_code":"A=(0,0)","controls":[],"notes":[]}'
                      }
                  }
              ]
          },
      ),
    ]

    monkeypatch.setattr(httpx, "AsyncClient", MockAsyncClient)
    monkeypatch.setattr("app.generator.asyncio.sleep", no_sleep)

    result = asyncio.run(
        generate_project(
            ApiSettings(base_url="https://example.com/v1", api_key="secret", model="gemini-2.5-pro"),
            GenerateRequest(image_data_url="data:image/png;base64,abc", prompt="", project_name="测试项目"),
        )
    )

    assert result.title == "测试"
    assert result.category == "平面几何"
    assert result.geogebra_code == "A=(0,0)"


def test_generate_project_normalizes_geogebra_code_list(monkeypatch) -> None:
    MockAsyncClient.responses = [
        MockResponse(
            200,
            payload={
                "choices": [
                    {
                        "message": {
                            "content": '{"title":"椭圆","summary":"列表代码","category":"椭圆","geogebra_code":["O=(0,0)","A=(1,0)","Circle(O,1)"],"controls":[],"notes":[]}'
                        }
                    }
                ]
            },
        ),
    ]

    monkeypatch.setattr(httpx, "AsyncClient", MockAsyncClient)

    result = asyncio.run(
        generate_project(
            ApiSettings(base_url="https://example.com/v1", api_key="secret", model="gemini-2.5-pro"),
            GenerateRequest(image_data_url="data:image/png;base64,abc", prompt="", project_name="测试项目"),
        )
    )

    assert result.geogebra_code == "O=(0,0)\nA=(1,0)\nCircle(O,1)"
    assert result.category == "椭圆"


def test_generate_project_surfaces_upstream_status(monkeypatch) -> None:
    MockAsyncClient.responses = [MockResponse(503, text="mirror unavailable")] * 3
    monkeypatch.setattr(httpx, "AsyncClient", MockAsyncClient)
    monkeypatch.setattr("app.generator.asyncio.sleep", no_sleep)

    try:
        asyncio.run(
            generate_project(
                ApiSettings(base_url="https://example.com/v1", api_key="secret", model="gemini-2.5-pro"),
                GenerateRequest(image_data_url="data:image/png;base64,abc", prompt="", project_name="测试项目"),
            )
        )
    except UpstreamServiceError as exc:
        assert exc.status_code == 503
        assert "mirror unavailable" in str(exc)
    else:
        raise AssertionError("Expected UpstreamServiceError")


def test_generate_project_normalizes_loose_model_output(monkeypatch) -> None:
    MockAsyncClient.responses = [
        MockResponse(
            200,
            payload={
                "choices": [
                    {
                        "message": {
                            "content": '{"summary":"只有摘要","code":["A=(0,0)"],"notes":"注意观察"}'
                        }
                    }
                ]
            },
        ),
    ]

    monkeypatch.setattr(httpx, "AsyncClient", MockAsyncClient)

    result = asyncio.run(
        generate_project(
            ApiSettings(base_url="https://example.com/v1", api_key="secret", model="gemini-2.5-pro"),
            GenerateRequest(image_data_url="data:image/png;base64,abc", prompt="", project_name="测试项目"),
        )
    )

    assert result.title == "测试项目"
    assert result.summary == "只有摘要"
    assert result.category == "其他"
    assert result.geogebra_code == "A=(0,0)"
    assert result.notes == ["注意观察"]


def test_generate_project_prompt_discourages_layout_commands() -> None:
    from app import generator

    assert "SetActiveView(...)" in generator.SYSTEM_PROMPT
    assert "ShowAxes(...)" in generator.SYSTEM_PROMPT
    assert "ShowGrid(...)" in generator.SYSTEM_PROMPT
