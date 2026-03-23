from __future__ import annotations

from typing import Any


class LayoutService:
    """Phan loai block layout bang heuristic de phuc vu preview va structuring."""

    def detect_layout(self, ocr_data: dict[str, Any]) -> dict[str, Any]:
        pages_out: list[dict[str, Any]] = []

        for page in ocr_data.get("pages", []):
            blocks_out: list[dict[str, Any]] = []
            for block in page.get("blocks", []):
                category = self._classify_block(block)
                blocks_out.append(
                    {
                        "category": category,
                        "text": block.get("text", ""),
                        "bbox": block.get("bbox", []),
                        "confidence": block.get("confidence", 0.0),
                    }
                )

            pages_out.append({"page": page["page"], "blocks": blocks_out})

        return {"pages": pages_out}

    def _classify_block(self, block: dict[str, Any]) -> str:
        text = (block.get("text") or "").strip()
        lower_text = text.lower()
        bbox = block.get("bbox") or []
        y_top = bbox[0].get("y", 999999) if bbox else 999999
        x_left = bbox[0].get("x", 999999) if bbox else 999999
        width = (bbox[1].get("x", 0) - bbox[0].get("x", 0)) if len(bbox) > 1 else 0

        if any(k in lower_text for k in ["signature", "chu ky", "ky ten", "nguoi ky"]):
            return "signature"
        if y_top < 90 and x_left < 180 and width < 350 and len(text) < 60:
            return "logo"
        if y_top < 180 and len(text) < 120:
            return "header"
        if self._looks_like_table(text):
            return "table"
        return "paragraph"

    @staticmethod
    def _looks_like_table(text: str) -> bool:
        if "|" in text:
            return True
        lines = [line for line in text.splitlines() if line.strip()]
        if not lines:
            return False
        score = 0
        for line in lines:
            tokens = [token for token in line.split(" ") if token]
            numeric_tokens = [t for t in tokens if any(ch.isdigit() for ch in t)]
            if len(tokens) >= 4 and len(numeric_tokens) >= 2:
                score += 1
        return score >= 2
