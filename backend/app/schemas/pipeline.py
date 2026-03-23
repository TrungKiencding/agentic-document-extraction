from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AgentContext:
    """Context chia se du lieu giua cac agent trong pipeline."""

    document_id: str
    file_path: str
    mime_type: str
    page_images: list[str] = field(default_factory=list)
    raw_ocr: dict[str, Any] = field(default_factory=dict)
    layout_data: dict[str, Any] = field(default_factory=dict)
    structured_data: dict[str, Any] = field(default_factory=dict)
    markdown_output: str = ""
    overlay_data: dict[str, Any] = field(default_factory=dict)
    confidence_score: float | None = None
