from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.output_service import OutputService


class OutputGeneratorAgent(BaseAgent):
    agent_name = "output-agent"

    def __init__(self) -> None:
        self.output_service = OutputService()

    def run(self, context: AgentContext) -> AgentContext:
        context.overlay_data = self.output_service.build_overlay_data(context.layout_data)
        return context
