from __future__ import annotations

import logging
from pathlib import Path

import cv2
import numpy as np
from pdf2image import convert_from_path

from app.services.storage_service import StorageService

logger = logging.getLogger(__name__)


class ImageService:
    """Xu ly PDF -> anh va cai thien chat luong OCR cho anh scan."""

    def __init__(self) -> None:
        self.storage = StorageService()

    def convert_pdf_to_images(self, document_id: str, pdf_path: Path) -> list[str]:
        pages = convert_from_path(str(pdf_path), dpi=300)
        image_paths: list[str] = []
        for idx, page in enumerate(pages, start=1):
            target = self.storage.build_page_image_path(document_id=document_id, page_number=idx)
            page.save(target, format="PNG")
            self._enhance_image(target)
            image_paths.append(str(target))
        logger.info("Da convert %s trang PDF cho document=%s", len(image_paths), document_id)
        return image_paths

    def normalize_image(self, document_id: str, image_path: Path) -> list[str]:
        target = self.storage.build_page_image_path(document_id=document_id, page_number=1)
        img = cv2.imread(str(image_path))
        if img is None:
            raise ValueError(f"Khong doc duoc anh: {image_path}")
        cv2.imwrite(str(target), img)
        self._enhance_image(target)
        return [str(target)]

    def _enhance_image(self, image_path: Path) -> None:
        """Tien xu ly anh: denoise + adaptive threshold de OCR on dinh hon."""

        img = cv2.imread(str(image_path))
        if img is None:
            return
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        denoise = cv2.fastNlMeansDenoising(gray, h=12)
        thr = cv2.adaptiveThreshold(
            denoise,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            2,
        )
        sharpen_kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
        sharpened = cv2.filter2D(thr, -1, sharpen_kernel)
        cv2.imwrite(str(image_path), sharpened)
