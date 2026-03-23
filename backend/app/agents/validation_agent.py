from app.agents.base import BaseAgent
from app.schemas.pipeline import AgentContext
from app.services.validation_service import ValidationService


class ValidationAgent(BaseAgent):
    agent_name = "validation-agent"

    def __init__(self) -> None:
        self.validation_service = ValidationService()

    def run(self, context: AgentContext) -> AgentContext:
        validation, confidence = self.validation_service.validate(context.structured_data, context.raw_ocr)
        context.structured_data["validation"] = validation
        context.confidence_score = confidence
        return context
