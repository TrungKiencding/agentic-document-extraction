from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.document import DocumentRecord, DocumentStatus


class DocumentService:
    """Xu ly CRUD metadata tai lieu trong SQLite."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create_document(self, *, original_filename: str, mime_type: str, file_path: str) -> DocumentRecord:
        record = DocumentRecord(
            original_filename=original_filename,
            mime_type=mime_type,
            file_path=file_path,
            status=DocumentStatus.uploaded,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_document(self, document_id: str) -> DocumentRecord | None:
        return self.db.query(DocumentRecord).filter(DocumentRecord.id == document_id).first()

    def update_status(
        self,
        record: DocumentRecord,
        *,
        status: DocumentStatus,
        current_step: str | None = None,
        error_message: str | None = None,
    ) -> DocumentRecord:
        record.status = status
        record.current_step = current_step
        record.error_message = error_message
        self.db.commit()
        self.db.refresh(record)
        return record

    def save_pipeline_result(
        self,
        record: DocumentRecord,
        *,
        page_images: list[str],
        raw_ocr: dict,
        layout_data: dict,
        structured_data: dict,
        markdown_output: str,
        overlay_data: dict,
        confidence_score: float,
    ) -> DocumentRecord:
        record.page_images = page_images
        record.raw_ocr = raw_ocr
        record.layout_data = layout_data
        record.structured_data = structured_data
        record.markdown_output = markdown_output
        record.overlay_data = overlay_data
        record.confidence_score = confidence_score
        record.status = DocumentStatus.completed
        record.current_step = "done"
        record.error_message = None
        self.db.commit()
        self.db.refresh(record)
        return record
