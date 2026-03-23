from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.vision_service import VisionService


class OCRAgent(BaseAgent):
    agent_name = "ocr-agent"

    def __init__(self) -> None:
        self.vision_service = VisionService()

    def run(self, context: AgentContext) -> AgentContext:
        context.raw_ocr = self.vision_service.run_ocr_for_pages(context.page_images)
        self.ensure_payload(context.raw_ocr, message="OCR khong tra ve du lieu")
        return context
