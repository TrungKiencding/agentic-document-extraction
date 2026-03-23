from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from google.cloud import vision

from app.config.settings import get_settings

logger = logging.getLogger(__name__)


class VisionService:
    """Wrapper cho Google Vision OCR voi output chuan hoa."""

    def __init__(self) -> None:
        self.settings = get_settings()
        if self.settings.google_application_credentials:
            os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = self.settings.google_application_credentials
        self.client = vision.ImageAnnotatorClient() if not self.settings.enable_mock_ocr else None

    def run_ocr_for_pages(self, page_images: list[str]) -> dict[str, Any]:
        if self.settings.enable_mock_ocr:
            return self._mock_ocr(page_images)

        pages_data: list[dict[str, Any]] = []
        all_text: list[str] = []
        for page_idx, img_path in enumerate(page_images, start=1):
            page_data = self._run_single_page_ocr(page_idx=page_idx, image_path=Path(img_path))
            pages_data.append(page_data)
            all_text.append(page_data["full_text"])
        return {
            "full_text": "\n\n".join(all_text).strip(),
            "pages": pages_data,
        }

    def _run_single_page_ocr(self, page_idx: int, image_path: Path) -> dict[str, Any]:
        content = image_path.read_bytes()
        image = vision.Image(content=content)
        response = self.client.document_text_detection(image=image)
        if response.error.message:
            raise RuntimeError(f"Loi OCR Google Vision: {response.error.message}")

        annotation = response.full_text_annotation
        blocks: list[dict[str, Any]] = []
        full_text = annotation.text or ""
        for page in annotation.pages:
            for block in page.blocks:
                block_text = self._collect_block_text(block)
                vertices = [
                    {"x": vertex.x, "y": vertex.y}
                    for vertex in block.bounding_box.vertices
                ]
                confidence = float(block.confidence) if block.confidence else 0.0
                blocks.append(
                    {
                        "text": block_text,
                        "bbox": vertices,
                        "confidence": confidence,
                        "block_type": str(block.block_type),
                    }
                )

        logger.info("OCR xong page=%s voi %s blocks", page_idx, len(blocks))
        return {
            "page": page_idx,
            "image_path": str(image_path),
            "full_text": full_text.strip(),
            "blocks": blocks,
        }

    @staticmethod
    def _collect_block_text(block: vision.Block) -> str:
        words: list[str] = []
        for paragraph in block.paragraphs:
            for word in paragraph.words:
                txt = "".join(symbol.text for symbol in word.symbols)
                words.append(txt)
        return " ".join(words).strip()

    @staticmethod
    def _mock_ocr(page_images: list[str]) -> dict[str, Any]:
        """Che do mock de chay local khi chua cau hinh key Vision."""

        pages = []
        for idx, img in enumerate(page_images, start=1):
            pages.append(
                {
                    "page": idx,
                    "image_path": img,
                    "full_text": "Mau OCR mock: Cong ty ABC\nNgay 2026-03-23\nEmail: demo@example.com",
                    "blocks": [
                        {
                            "text": "Cong ty ABC",
                            "bbox": [{"x": 10, "y": 10}, {"x": 400, "y": 10}, {"x": 400, "y": 60}, {"x": 10, "y": 60}],
                            "confidence": 0.91,
                            "block_type": "TEXT",
                        },
                        {
                            "text": "Ngay 2026-03-23 Email: demo@example.com",
                            "bbox": [{"x": 10, "y": 80}, {"x": 650, "y": 80}, {"x": 650, "y": 130}, {"x": 10, "y": 130}],
                            "confidence": 0.87,
                            "block_type": "TEXT",
                        },
                    ],
                }
            )
        return {
            "full_text": "\n".join(page["full_text"] for page in pages),
            "pages": pages,
        }
