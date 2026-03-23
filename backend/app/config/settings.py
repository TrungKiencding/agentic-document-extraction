from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Cau hinh trung tam cho he thong Agentic Document Extraction."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "He thong Agentic Document Extraction"
    app_env: Literal["dev", "staging", "prod"] = "dev"
    api_prefix: str = "/api/v1"
    log_level: str = "INFO"

    base_dir: Path = Field(default=Path(__file__).resolve().parents[3])
    data_dir: Path = Field(default=Path(__file__).resolve().parents[3] / "data")
    upload_dir: Path = Field(default=Path(__file__).resolve().parents[3] / "data" / "uploads")
    image_dir: Path = Field(default=Path(__file__).resolve().parents[3] / "data" / "images")
    output_dir: Path = Field(default=Path(__file__).resolve().parents[3] / "data" / "outputs")
    db_url: str = Field(default="sqlite:///./data/metadata.db")

    google_application_credentials: str | None = None
    google_cloud_project: str | None = None
    enable_mock_ocr: bool = False

    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"
    use_celery: bool = True

    max_file_size_mb: int = 20


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.image_dir.mkdir(parents=True, exist_ok=True)
    settings.output_dir.mkdir(parents=True, exist_ok=True)
    return settings
