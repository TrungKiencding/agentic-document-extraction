from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.semantic_service import SemanticService


class SemanticStructuringAgent(BaseAgent):
    agent_name = "semantic-agent"

    def __init__(self) -> None:
        self.semantic_service = SemanticService()

    def run(self, context: AgentContext) -> AgentContext:
        structured, markdown = self.semantic_service.build_structure(context.raw_ocr, context.layout_data)
        context.structured_data = structured
        context.markdown_output = markdown
        return context
