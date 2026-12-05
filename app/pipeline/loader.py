from __future__ import annotations

import csv
import io
from pathlib import Path

from docx import Document
import pymupdf


SUPPORTED_EXTENSIONS = frozenset({".pdf", ".docx", ".txt", ".csv"})


class UnsupportedFileTypeError(ValueError):
    def __init__(self, extension: str) -> None:
        allowed = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        super().__init__(
            f"Unsupported file type '{extension or '(none)'}'. Allowed types: {allowed}"
        )
        self.extension = extension
        self.allowed = allowed


def normalize_extension(filename: str) -> str:
    return Path(filename).suffix.lower()


def extract_text(filename: str, content: bytes) -> str:
    extension = normalize_extension(filename)
    if extension not in SUPPORTED_EXTENSIONS:
        raise UnsupportedFileTypeError(extension)

    if extension == ".txt":
        return _decode_text(content)
    if extension == ".csv":
        return _extract_csv(content)
    if extension == ".docx":
        return _extract_docx(content)
    if extension == ".pdf":
        return _extract_pdf(content)
    raise UnsupportedFileTypeError(extension)


def _decode_text(content: bytes) -> str:
    for encoding in ("utf-8", "utf-8-sig", "latin-1"):
        try:
            return content.decode(encoding)
        except UnicodeDecodeError:
            continue
    return content.decode("utf-8", errors="replace")


def _extract_csv(content: bytes) -> str:
    text = _decode_text(content)
    reader = csv.reader(io.StringIO(text))
    rows = [", ".join(cell.strip() for cell in row if cell.strip()) for row in reader]
    return "\n".join(row for row in rows if row)


def _extract_docx(content: bytes) -> str:
    try:
        document = Document(io.BytesIO(content))
    except Exception as exc:
        raise ValueError("Unable to extract text from DOCX upload") from exc
    chunks: list[str] = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if cells:
                chunks.append(" | ".join(cells))
    return "\n".join(chunks)


def _extract_pdf(content: bytes) -> str:
    try:
        with pymupdf.open(stream=content, filetype="pdf") as pdf:
            chunks: list[str] = []
            for page in pdf:
                page_text = page.get_text("text").strip()
                if page_text:
                    chunks.append(page_text)
    except Exception as exc:  # corrupt or non-PDF bytes labeled .pdf
        raise ValueError("Unable to extract text from PDF upload") from exc
    return "\n\n".join(chunks)
