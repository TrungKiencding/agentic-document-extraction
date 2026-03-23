from __future__ import annotations

import logging
from abc import ABC, abstractmethod
from typing import Any

from tenacity import RetryError, retry, stop_after_attempt, wait_exponential

from app.schemas.pipeline import AgentContext

logger = logging.getLogger(__name__)


class BaseAgent(ABC):
    """Agent co retry logic, logging va interface input/output ro rang."""

    agent_name: str = "base-agent"

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=8), reraise=True)
    def execute(self, context: AgentContext) -> AgentContext:
        logger.info("[%s] Bat dau xu ly document=%s", self.agent_name, context.document_id)
        result = self.run(context)
        logger.info("[%s] Hoan tat document=%s", self.agent_name, context.document_id)
        return result

    @abstractmethod
    def run(self, context: AgentContext) -> AgentContext:
        raise NotImplementedError

    def safe_execute(self, context: AgentContext) -> AgentContext:
        try:
            return self.execute(context)
        except RetryError as err:
            logger.exception("[%s] Retry that bai: %s", self.agent_name, err)
            raise
        except Exception:
            logger.exception("[%s] Loi khong xac dinh", self.agent_name)
            raise

    @staticmethod
    def ensure_payload(value: Any, *, message: str) -> Any:
        if value is None:
            raise ValueError(message)
        return value
