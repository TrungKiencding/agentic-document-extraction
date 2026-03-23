from __future__ import annotations

from typing import Any


class OutputService:
    """Tong hop output cuoi de phuc vu API result + visualize."""

    def build_overlay_data(self, layout_data: dict[str, Any]) -> dict[str, Any]:
        overlays: list[dict[str, Any]] = []
        for page in layout_data.get("pages", []):
            for block in page.get("blocks", []):
                overlays.append(
                    {
                        "page": page.get("page"),
                        "category": block.get("category"),
                        "bbox": block.get("bbox", []),
                        "text": block.get("text", ""),
                        "confidence": block.get("confidence", 0.0),
                    }
                )
        return {"overlays": overlays}

    def build_final_payload(
        self,
        structured_data: dict[str, Any],
        markdown_output: str,
        layout_data: dict[str, Any],
        validation: dict[str, Any],
        confidence_score: float,
    ) -> dict[str, Any]:
        return {
            "structured_data": structured_data,
            "markdown": markdown_output,
            "layout": layout_data,
            "validation": validation,
            "confidence_score": confidence_score,
        }
