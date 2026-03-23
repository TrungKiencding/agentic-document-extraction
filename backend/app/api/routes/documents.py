from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config.settings import get_settings
from app.core.database import get_db
from app.models.document import DocumentStatus
from app.schemas.document import (
    ProcessResponse,
    ResultResponse,
    StatusResponse,
    UploadResponse,
    VisualizeResponse,
)
from app.services.agent_manager import AgentManager
from app.services.document_service import DocumentService
from app.services.storage_service import StorageService

router = APIRouter(tags=["documents"])
settings = get_settings()


@router.post("/upload", response_model=UploadResponse)
async def upload_document(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    allowed = {"application/pdf", "image/png", "image/jpeg", "image/jpg", "image/webp"}
    if file.content_type not in allowed:
        raise HTTPException(status_code=400, detail="Dinh dang file khong duoc ho tro")

    content = await file.read()
    if len(content) > settings.max_file_size_mb * 1024 * 1024:
        raise HTTPException(status_code=400, detail=f"File vuot qua gioi han {settings.max_file_size_mb}MB")
    await file.seek(0)

    doc_service = DocumentService(db)
    temp = doc_service.create_document(
        original_filename=file.filename or "document",
        mime_type=file.content_type or "application/octet-stream",
        file_path="pending",
    )
    storage = StorageService()
    stored_path = await storage.save_upload(file=file, document_id=temp.id)
    temp.file_path = str(stored_path)
    db.commit()
    db.refresh(temp)
    return UploadResponse(document_id=temp.id, status=temp.status)


@router.post("/process/{document_id}", response_model=ProcessResponse)
def process_document(
    document_id: str,
    start_from_step: str | None = None,
    db: Session = Depends(get_db),
) -> ProcessResponse:
    doc_service = DocumentService(db)
    record = doc_service.get_document(document_id)
    if not record:
        raise HTTPException(status_code=404, detail="Khong tim thay tai lieu")

    doc_service.update_status(record, status=DocumentStatus.queued, current_step="queued")

    if settings.use_celery:
        try:
            from worker.tasks import run_pipeline_task

            run_pipeline_task.delay(document_id=document_id, start_from_step=start_from_step)
        except Exception as err:
            raise HTTPException(status_code=500, detail=f"Khong trigger duoc Celery task: {err}") from err
        return ProcessResponse(
            document_id=document_id,
            status=DocumentStatus.queued,
            message="Da dua vao hang doi Celery",
        )

    AgentManager(db).process(document_id=document_id, start_from_step=start_from_step)
    return ProcessResponse(
        document_id=document_id,
        status=DocumentStatus.processing,
        message="Dang xu ly dong bo",
    )


@router.get("/result/{document_id}", response_model=ResultResponse)
def get_result(document_id: str, db: Session = Depends(get_db)) -> ResultResponse:
    record = DocumentService(db).get_document(document_id)
    if not record:
        raise HTTPException(status_code=404, detail="Khong tim thay tai lieu")
    return ResultResponse(
        document_id=record.id,
        status=record.status,
        confidence_score=record.confidence_score,
        markdown=record.markdown_output,
        data=record.structured_data,
        layout=record.layout_data,
    )


@router.get("/status/{document_id}", response_model=StatusResponse)
def get_status(document_id: str, db: Session = Depends(get_db)) -> StatusResponse:
    record = DocumentService(db).get_document(document_id)
    if not record:
        raise HTTPException(status_code=404, detail="Khong tim thay tai lieu")
    return StatusResponse(
        document_id=record.id,
        status=record.status,
        current_step=record.current_step,
        error_message=record.error_message,
        updated_at=record.updated_at,
    )


@router.get("/visualize/{document_id}", response_model=VisualizeResponse)
def visualize(document_id: str, db: Session = Depends(get_db)) -> VisualizeResponse:
    record = DocumentService(db).get_document(document_id)
    if not record:
        raise HTTPException(status_code=404, detail="Khong tim thay tai lieu")
    overlays = (record.overlay_data or {}).get("overlays", [])
    pages = [f"/api/v1/files/{Path(path).name}" for path in (record.page_images or [])]
    return VisualizeResponse(document_id=record.id, overlays=overlays, pages=pages)


@router.get("/files/{filename}")
def get_generated_file(filename: str) -> FileResponse:
    for base in [settings.image_dir, settings.upload_dir]:
        path = base / filename
        if path.exists() and path.is_file():
            return FileResponse(path)
    raise HTTPException(status_code=404, detail="Khong tim thay file")
