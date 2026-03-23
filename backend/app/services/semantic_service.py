from __future__ import annotations

import re
from typing import Any


class SemanticService:
    """Bien doi OCR text thanh markdown va JSON co cau truc."""

    FIELD_PATTERNS: dict[str, str] = {
        "email": r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+",
        "phone": r"(\+?\d[\d\-\s]{8,}\d)",
        "date": r"\b(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{4})\b",
    }

    def build_structure(self, ocr_data: dict[str, Any], layout_data: dict[str, Any]) -> tuple[dict[str, Any], str]:
        full_text = ocr_data.get("full_text", "")
        lines = [line.strip() for line in full_text.splitlines() if line.strip()]

        title = lines[0] if lines else "Tai lieu"
        sections = self._extract_sections(lines)
        fields = self._extract_fields(full_text)

        structured = {
            "title": title,
            "sections": sections,
            "fields": fields,
            "layout_summary": self._layout_summary(layout_data),
        }
        markdown = self._to_markdown(structured, lines)
        return structured, markdown

    def _extract_sections(self, lines: list[str]) -> list[dict[str, Any]]:
        sections: list[dict[str, Any]] = []
        current = {"heading": "Noi dung", "items": []}
        for line in lines:
            if self._looks_like_heading(line):
                if current["items"]:
                    sections.append(current)
                current = {"heading": line, "items": []}
            else:
                current["items"].append(line)
        if current["items"]:
            sections.append(current)
        return sections

    def _extract_fields(self, text: str) -> dict[str, Any]:
        fields: dict[str, Any] = {}
        for key, pattern in self.FIELD_PATTERNS.items():
            match = re.search(pattern, text)
            fields[key] = match.group(1) if match and match.groups() else (match.group(0) if match else None)

        fio_match = re.search(r"(Ho ten|Full Name|Nguoi nhan)[:\s]+([^\n]+)", text, flags=re.IGNORECASE)
        address_match = re.search(r"(Dia chi|Address)[:\s]+([^\n]+)", text, flags=re.IGNORECASE)
        fields["fio"] = fio_match.group(2).strip() if fio_match else None
        fields["address"] = address_match.group(2).strip() if address_match else None
        return fields

    @staticmethod
    def _layout_summary(layout_data: dict[str, Any]) -> dict[str, int]:
        summary: dict[str, int] = {}
        for page in layout_data.get("pages", []):
            for block in page.get("blocks", []):
                cat = block.get("category", "unknown")
                summary[cat] = summary.get(cat, 0) + 1
        return summary

    @staticmethod
    def _looks_like_heading(line: str) -> bool:
        if len(line) <= 4:
            return False
        return line.isupper() or line.endswith(":")

    @staticmethod
    def _to_markdown(structured: dict[str, Any], lines: list[str]) -> str:
        md_lines = [f"# {structured['title']}", "", "## Truong trich xuat", ""]
        for key, value in structured["fields"].items():
            md_lines.append(f"- **{key}**: {value or 'khong xac dinh'}")

        md_lines.extend(["", "## Cac phan noi dung", ""])
        for section in structured["sections"]:
            md_lines.append(f"### {section['heading']}")
            for item in section["items"]:
                md_lines.append(f"- {item}")
            md_lines.append("")

        md_lines.extend(["## OCR Raw Text", "", "```text"])
        md_lines.extend(lines[:120])
        md_lines.append("```")
        return "\n".join(md_lines).strip()
