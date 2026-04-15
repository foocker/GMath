from __future__ import annotations

import json
import os
from pathlib import Path

from .schemas import ApiSettings


def _data_dir() -> Path:
    root = Path(os.getenv("MATHMOVER_DATA_DIR", Path(__file__).resolve().parents[1] / "data"))
    root.mkdir(parents=True, exist_ok=True)
    return root


def _settings_path() -> Path:
    return _data_dir() / "settings.json"


def load_settings() -> ApiSettings:
    path = _settings_path()
    if not path.exists():
        return ApiSettings()
    return ApiSettings.model_validate_json(path.read_text(encoding="utf-8"))


def save_settings(settings: ApiSettings) -> ApiSettings:
    cleaned = ApiSettings(
        base_url=settings.base_url.strip().rstrip("/"),
        api_key=settings.api_key.strip(),
        model=settings.model.strip() or "gemini-2.5-pro",
    )
    _settings_path().write_text(json.dumps(cleaned.model_dump(), ensure_ascii=False, indent=2), encoding="utf-8")
    return cleaned

