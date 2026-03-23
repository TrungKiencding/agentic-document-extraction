from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile

from app.config.settings import get_settings


class StorageService:
    """Quan ly luu tru file goc va duong dan output."""

    def __init__(self) -> None:
        self.settings = get_settings()

    async def save_upload(self, file: UploadFile, document_id: str) -> Path:
        suffix = Path(file.filename or "document").suffix.lower()
        filename = f"{document_id}{suffix}"
        target = self.settings.upload_dir / filename
        content = await file.read()
        target.write_bytes(content)
        return target

    def build_page_image_path(self, document_id: str, page_number: int) -> Path:
        return self.settings.image_dir / f"{document_id}_page_{page_number}.png"

    def build_output_path(self, document_id: str) -> Path:
        run_id = uuid4().hex[:8]
        return self.settings.output_dir / f"{document_id}_{run_id}.json"
