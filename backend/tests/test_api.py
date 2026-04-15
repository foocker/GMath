from __future__ import annotations

import os
from pathlib import Path

from fastapi.testclient import TestClient

os.environ["MATHMOVER_DATA_DIR"] = str(Path(__file__).parent / ".data")

from app.main import app


client = TestClient(app)


def test_settings_roundtrip() -> None:
    response = client.put(
        "/api/settings",
        json={
            "base_url": "https://example.com/v1/ ",
            "api_key": " secret ",
            "model": "gemini-2.5-pro",
        },
    )
    assert response.status_code == 200
    assert response.json() == {
        "base_url": "https://example.com/v1",
        "api_key": "secret",
        "model": "gemini-2.5-pro",
    }

    response = client.get("/api/settings")
    assert response.status_code == 200
    assert response.json()["base_url"] == "https://example.com/v1"


def test_export_html_contains_project_content() -> None:
    response = client.post(
        "/api/export/html",
        json={
            "project_name": "圆锥曲线课件",
            "original_prompt": "解释椭圆定义",
            "generation": {
                "title": "椭圆焦点演示",
                "summary": "展示焦点到动点距离和不变",
                "category": "解析几何",
                "geogebra_code": "A=(0,0)\nB=(2,0)",
                "controls": [{"key": "t", "label": "t", "min": 0, "max": 1, "step": 0.01, "value": 0.5}],
                "notes": ["先介绍焦点定义"],
            },
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "圆锥曲线课件.html"
    assert "椭圆焦点演示" in payload["content"]
    assert "A=(0,0)" in payload["content"]


def test_export_geogebra_uses_source_image_name_for_filename() -> None:
    response = client.post(
        "/api/export/geogebra",
        json={
            "project_name": "解析几何_2026-04-15 18:20",
            "source_image_name": "case1.png",
            "original_prompt": "",
            "generation": {
                "title": "椭圆焦点演示",
                "summary": "展示焦点到动点距离和不变",
                "category": "解析几何",
                "geogebra_code": "A=(0,0)\nB=(2,0)",
                "controls": [],
                "notes": [],
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["filename"] == "case1.ggb"
    assert payload["mime_type"] == "application/vnd.geogebra.file"
