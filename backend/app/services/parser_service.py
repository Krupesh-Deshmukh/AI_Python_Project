"""Document parsing service supporting PDF, DOCX, and plain-text resumes."""

from __future__ import annotations

import io
from pathlib import Path

from docx import Document
from pypdf import PdfReader

from app.config.settings import settings


class DocumentParseError(ValueError):
    """Raised when an uploaded document cannot be parsed into usable text."""


def extract_text_from_bytes(filename: str, content: bytes) -> tuple[str, str]:
    """Extract plain text from uploaded bytes.

    Returns:
        (extracted_text, source_type) where source_type is 'pdf', 'docx', or 'txt'.
    """
    ext = Path(filename).suffix.lower()
    if ext not in settings.allowed_extensions:
        allowed = ", ".join(settings.allowed_extensions)
        raise DocumentParseError(f"Unsupported file format '{ext or 'unknown'}'. Allowed: {allowed}.")

    max_bytes = settings.max_upload_mb * 1024 * 1024
    if not content:
        raise DocumentParseError("Uploaded file is empty.")
    if len(content) > max_bytes:
        raise DocumentParseError(
            f"File exceeds the maximum allowed size of {settings.max_upload_mb} MB."
        )

    if ext == ".pdf":
        return _parse_pdf(content), "pdf"
    if ext == ".docx":
        return _parse_docx(content), "docx"
    return _parse_txt(content), "txt"


def _parse_pdf(content: bytes) -> str:
    try:
        reader = PdfReader(io.BytesIO(content))
        pages_text: list[str] = []
        for page in reader.pages:
            page_text = page.extract_text() or ""
            if page_text.strip():
                pages_text.append(page_text)
        combined = "\n".join(pages_text).strip()
    except Exception as exc:
        raise DocumentParseError(f"Could not read PDF file: {exc}") from exc

    if len(combined) < settings.min_resume_chars:
        raise DocumentParseError(
            "This PDF appears to be scanned or image-only (no selectable text found). "
            "Please upload a text-based PDF/DOCX or paste your resume text directly."
        )
    return combined[: settings.max_resume_chars]


def _parse_docx(content: bytes) -> str:
    try:
        doc = Document(io.BytesIO(content))
        parts: list[str] = []
        for para in doc.paragraphs:
            if para.text.strip():
                parts.append(para.text.strip())
        # Also read text inside layout tables (common in modern resume templates)
        for table in doc.tables:
            for row in table.rows:
                row_vals = [cell.text.strip() for cell in row.cells if cell.text.strip()]
                if row_vals:
                    parts.append(" | ".join(dict.fromkeys(row_vals)))
        combined = "\n".join(parts).strip()
    except Exception as exc:
        raise DocumentParseError(f"Could not read DOCX file: {exc}") from exc

    if len(combined) < settings.min_resume_chars:
        raise DocumentParseError(
            "The DOCX file does not contain enough readable text (minimum 40 characters)."
        )
    return combined[: settings.max_resume_chars]


def _parse_txt(content: bytes) -> str:
    for encoding in ("utf-8-sig", "utf-8", "latin-1"):
        try:
            text = content.decode(encoding).strip()
            break
        except UnicodeDecodeError:
            text = ""
    if len(text) < settings.min_resume_chars:
        raise DocumentParseError(
            "The text file is too short or unreadable (minimum 40 characters required)."
        )
    return text[: settings.max_resume_chars]
