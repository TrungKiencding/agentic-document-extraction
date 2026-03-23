from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.layout_service import LayoutService


class LayoutDetectionAgent(BaseAgent):
    agent_name = "layout-agent"

    def __init__(self) -> None:
        self.layout_service = LayoutService()

    def run(self, context: AgentContext) -> AgentContext:
        context.layout_data = self.layout_service.detect_layout(context.raw_ocr)
        return context
