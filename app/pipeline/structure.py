from __future__ import annotations

import re
from typing import Any


def clean_text(text: str) -> str:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"[ \t]{2,}", " ", text)
    return text.strip()


def structure_record(
    *,
    filename: str,
    language: str,
    redacted_text: str,
    redaction_report: dict[str, Any],
) -> dict[str, Any]:
    lines = [line.strip() for line in redacted_text.splitlines() if line.strip()]
    return {
        "document": {
            "filename": filename,
            "language": language,
            "line_count": len(lines),
            "char_count": len(redacted_text),
        },
        "fields": {
            "title": lines[0] if lines else None,
            "summary_hint": next(
                (line for line in lines if line.lower().startswith("summary")),
                None,
            ),
        },
        "redacted_text": redacted_text,
        "redaction_report": redaction_report,
        "ai_ready": True,
        "format": "zimsovereign.v1",
    }
