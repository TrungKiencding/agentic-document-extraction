from __future__ import annotations

import re
from datetime import datetime
from typing import Any


class ValidationService:
    """Kiem tra tinh hop le du lieu va tinh confidence tong hop."""

    def validate(self, structured_data: dict[str, Any], ocr_data: dict[str, Any]) -> tuple[dict[str, Any], float]:
        fields = structured_data.get("fields", {})
        issues: list[str] = []
        score = 1.0

        email = fields.get("email")
        if email and not re.fullmatch(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", email):
            issues.append("Email khong hop le")
            score -= 0.1

        phone = fields.get("phone")
        if phone and not re.fullmatch(r"\+?\d[\d\-\s]{8,}\d", phone):
            issues.append("So dien thoai khong hop le")
            score -= 0.1

        date = fields.get("date")
        if date and not self._is_valid_date(date):
            issues.append("Ngay thang khong dung dinh dang")
            score -= 0.1

        block_conf = self._average_block_confidence(ocr_data)
        score = max(0.0, min(1.0, (score * 0.6) + (block_conf * 0.4)))

        return {"issues": issues, "is_valid": len(issues) == 0}, round(score, 4)

    @staticmethod
    def _is_valid_date(date_str: str) -> bool:
        for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"):
            try:
                datetime.strptime(date_str, fmt)
                return True
            except ValueError:
                continue
        return False

    @staticmethod
    def _average_block_confidence(ocr_data: dict[str, Any]) -> float:
        confs: list[float] = []
        for page in ocr_data.get("pages", []):
            for block in page.get("blocks", []):
                confs.append(float(block.get("confidence", 0.0)))
        if not confs:
            return 0.5
        return sum(confs) / len(confs)
