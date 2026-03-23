from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.services.agent_manager import AgentManager
from worker.celery_app import celery_app


@celery_app.task(name="worker.tasks.run_pipeline_task", bind=True, autoretry_for=(Exception,), retry_backoff=True, max_retries=3)
def run_pipeline_task(self, document_id: str, start_from_step: str | None = None) -> None:
    """Task Celery goi Agent Manager xu ly tai lieu bat dong bo."""

    db: Session = SessionLocal()
    try:
        AgentManager(db).process(document_id=document_id, start_from_step=start_from_step)
    finally:
        db.close()
