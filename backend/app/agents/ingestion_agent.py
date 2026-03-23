from pathlib import Path

from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.image_service import ImageService


class IngestionAgent(BaseAgent):
    agent_name = "ingestion-agent"

    def __init__(self) -> None:
        self.image_service = ImageService()

    def run(self, context: AgentContext) -> AgentContext:
        src = Path(context.file_path)
        if context.mime_type == "application/pdf":
            context.page_images = self.image_service.convert_pdf_to_images(context.document_id, src)
        else:
            context.page_images = self.image_service.normalize_image(context.document_id, src)
        self.ensure_payload(context.page_images, message="Khong tao duoc page image")
        return context
