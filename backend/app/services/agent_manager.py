from __future__ import annotations

import logging
from typing import Callable

from sqlalchemy.orm import Session

from app.agents.ingestion_agent import IngestionAgent
from app.agents.layout_agent import LayoutDetectionAgent
from app.agents.ocr_agent import OCRAgent
from app.agents.output_agent import OutputGeneratorAgent
from app.agents.semantic_agent import SemanticStructuringAgent
from app.agents.validation_agent import ValidationAgent
from app.models.document import DocumentStatus
from app.schemas.pipeline import AgentContext
from app.services.document_service import DocumentService

logger = logging.getLogger(__name__)


class AgentManager:
    """Dieu phoi pipeline Agentic va cho phep re-run theo tung step."""

    def __init__(self, db: Session) -> None:
        self.db = db
        self.document_service = DocumentService(db)
        self.steps: list[tuple[str, Callable[[AgentContext], AgentContext]]] = [
            ("ingestion", IngestionAgent().safe_execute),
            ("ocr", OCRAgent().safe_execute),
            ("layout", LayoutDetectionAgent().safe_execute),
            ("semantic", SemanticStructuringAgent().safe_execute),
            ("validation", ValidationAgent().safe_execute),
            ("output", OutputGeneratorAgent().safe_execute),
        ]

    def process(self, document_id: str, start_from_step: str | None = None) -> None:
        record = self.document_service.get_document(document_id)
        if not record:
            raise ValueError(f"Khong tim thay document_id={document_id}")

        context = AgentContext(
            document_id=record.id,
            file_path=record.file_path,
            mime_type=record.mime_type,
            page_images=record.page_images or [],
            raw_ocr=record.raw_ocr or {},
            layout_data=record.layout_data or {},
            structured_data=record.structured_data or {},
            markdown_output=record.markdown_output or "",
            overlay_data=record.overlay_data or {},
            confidence_score=record.confidence_score,
        )

        self.document_service.update_status(record, status=DocumentStatus.processing, current_step="starting")

        execute = False if start_from_step else True
        try:
            for step_name, step_handler in self.steps:
                if start_from_step and step_name == start_from_step:
                    execute = True
                if not execute:
                    continue
                logger.info("Chay step=%s cho document=%s", step_name, record.id)
                self.document_service.update_status(record, status=DocumentStatus.processing, current_step=step_name)
                context = step_handler(context)

            self.document_service.save_pipeline_result(
                record,
                page_images=context.page_images,
                raw_ocr=context.raw_ocr,
                layout_data=context.layout_data,
                structured_data=context.structured_data,
                markdown_output=context.markdown_output,
                overlay_data=context.overlay_data,
                confidence_score=context.confidence_score or 0.0,
            )
            logger.info("Pipeline hoan tat document=%s", record.id)
        except Exception as err:
            self.document_service.update_status(
                record,
                status=DocumentStatus.failed,
                current_step=record.current_step or "unknown",
                error_message=str(err),
            )
            raise
