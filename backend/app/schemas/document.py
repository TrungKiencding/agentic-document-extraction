from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from app.models.document import DocumentStatus


class UploadResponse(BaseModel):
    document_id: str
    status: DocumentStatus


class ProcessResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    message: str


class StatusResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    current_step: str | None
    error_message: str | None
    updated_at: datetime


class ResultResponse(BaseModel):
    document_id: str
    status: DocumentStatus
    confidence_score: float | None
    markdown: str | None
    data: dict[str, Any] | None
    layout: dict[str, Any] | None


class VisualizeResponse(BaseModel):
    document_id: str
    overlays: list[dict[str, Any]] = Field(default_factory=list)
    pages: list[str] = Field(default_factory=list)
