from __future__ import annotations

from typing import List
from pydantic import BaseModel, Field, field_validator


class ApiSettings(BaseModel):
    base_url: str = ""
    api_key: str = ""
    model: str = "gemini-2.5-pro"


class ControlDefinition(BaseModel):
    key: str
    label: str
    min: float = 0
    max: float = 1
    step: float = 0.01
    value: float = 0.5


class GeneratedProject(BaseModel):
    title: str
    summary: str
    category: str = "其他"
    geogebra_code: str
    controls: List[ControlDefinition] = Field(default_factory=list)
    notes: List[str] = Field(default_factory=list)

    @field_validator("title", mode="before")
    @classmethod
    def normalize_title(cls, value: str | None) -> str:
        return (value or "未命名课件").strip() or "未命名课件"

    @field_validator("summary", mode="before")
    @classmethod
    def normalize_summary(cls, value: str | None) -> str:
        return (value or "基于原图生成的交互画板").strip() or "基于原图生成的交互画板"

    @field_validator("category", mode="before")
    @classmethod
    def normalize_category(cls, value: str | None) -> str:
        allowed = {"椭圆", "双曲线", "抛物线", "圆", "函数", "平面几何", "立体几何", "数列", "其他"}
        normalized = (value or "其他").strip()
        return normalized if normalized in allowed else "其他"

    @field_validator("geogebra_code", mode="before")
    @classmethod
    def normalize_geogebra_code(cls, value: str | list[str]) -> str:
        if isinstance(value, str):
            return value
        if isinstance(value, list):
            return "\n".join(str(item).strip() for item in value if str(item).strip())
        raise TypeError("geogebra_code must be a string or list of strings")

    @field_validator("notes", mode="before")
    @classmethod
    def normalize_notes(cls, value: list[str] | str | None) -> list[str]:
        if value is None:
            return []
        if isinstance(value, str):
            stripped = value.strip()
            return [stripped] if stripped else []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        return []


class GenerateRequest(BaseModel):
    project_name: str = "未命名课件"
    prompt: str = ""
    image_data_url: str


class ExportRequest(BaseModel):
    project_name: str
    source_image_name: str = ""
    original_prompt: str = ""
    generation: GeneratedProject


class ExportPayload(BaseModel):
    filename: str
    content: str
    mime_type: str
