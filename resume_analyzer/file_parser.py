"""Document validation and text extraction for PDF, DOCX, and plain text resumes."""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

import docx
import pymupdf

SUPPORTED_EXTENSIONS = {".pdf", ".docx"}


class DocumentValidationError(ValueError):
    """Raised when an uploaded or pasted resume fails safety or content validation."""


@dataclass(frozen=True)
class ExtractedDocument:
    """Result of validating and extracting text from a resume input."""

    raw_text: str
    source_type: Literal["pdf", "docx", "text"]
    file_name: str | None = None
    page_count: int = 1
    is_likely_scanned: bool = False
    warnings: tuple[str, ...] = ()


def validate_upload_metadata(
    file_name: str,
    file_bytes: bytes,
    max_upload_bytes: int,
) -> str:
    """Validate file extension, non-empty payload, and size limit. Returns normalized extension."""
    if not file_name or not file_name.strip():
        raise DocumentValidationError("Uploaded file is missing a valid filename.")

    ext = Path(file_name).suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        raise DocumentValidationError(
            f"Unsupported file type '{ext or 'unknown'}'. Please upload a .pdf or .docx file, or paste your resume text."
        )

    if not file_bytes:
        raise DocumentValidationError("The uploaded file is empty (0 bytes).")

    if len(file_bytes) > max_upload_bytes:
        max_mb = max_upload_bytes / (1024 * 1024)
        raise DocumentValidationError(
            f"File exceeds the maximum allowed size of {max_mb:.0f} MB."
        )

    return ext


def extract_pdf_text(file_bytes: bytes, file_name: str | None = None) -> ExtractedDocument:
    """Extract text from a PDF using PyMuPDF, detecting encrypted or likely scanned PDFs."""
    try:
        doc = pymupdf.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise DocumentValidationError(
            "Unable to open the PDF file. It may be corrupted or not a valid PDF."
        ) from exc

    try:
        if doc.needs_pass:
            raise DocumentValidationError(
                "This PDF is password-protected or encrypted. Please upload an unlocked PDF or paste your resume text."
            )

        page_count = len(doc)
        if page_count == 0:
            raise DocumentValidationError("The uploaded PDF contains no pages.")

        pages_text: list[str] = []
        image_count = 0
        for page in doc:
            text = page.get_text("text") or ""
            pages_text.append(text.strip())
            try:
                image_count += len(page.get_images(full=False))
            except (RuntimeError, ValueError):
                image_count += 0

        combined = "\n\n".join(part for part in pages_text if part).strip()
        if not combined:
            if image_count > 0:
                raise DocumentValidationError(
                    "No selectable text was found in this PDF; it appears to be a scanned or image-only PDF. "
                    "OCR is not supported in this MVP. Please export a text-based PDF/DOCX or paste your resume text."
                )
            raise DocumentValidationError(
                "No extractable text was found in the uploaded PDF."
            )

        warnings: list[str] = []
        likely_scanned = False
        # Heuristic: very little text across pages that contain embedded images.
        if len(combined) < 120 and image_count >= page_count:
            likely_scanned = True
            warnings.append(
                "Very little selectable text was extracted and images were detected. "
                "Part of this PDF may be scanned; OCR is not included in this MVP."
            )

        return ExtractedDocument(
            raw_text=combined,
            source_type="pdf",
            file_name=file_name,
            page_count=page_count,
            is_likely_scanned=likely_scanned,
            warnings=tuple(warnings),
        )
    finally:
        doc.close()


def extract_docx_text(file_bytes: bytes, file_name: str | None = None) -> ExtractedDocument:
    """Extract paragraph and table text from a DOCX file using python-docx."""
    try:
        document = docx.Document(io.BytesIO(file_bytes))
    except Exception as exc:
        raise DocumentValidationError(
            "Unable to open the DOCX file. It may be corrupted, encrypted, or not a valid .docx document."
        ) from exc

    blocks: list[str] = []
    for para in document.paragraphs:
        text = para.text.strip()
        if text:
            blocks.append(text)

    for table in document.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                # Deduplicate adjacent merged-cell repeats while preserving order.
                deduped: list[str] = []
                for cell_text in row_cells:
                    if not deduped or deduped[-1] != cell_text:
                        deduped.append(cell_text)
                blocks.append(" | ".join(deduped))

    combined = "\n".join(blocks).strip()
    if not combined:
        raise DocumentValidationError(
            "No extractable text was found in the uploaded DOCX file."
        )

    return ExtractedDocument(
        raw_text=combined,
        source_type="docx",
        file_name=file_name,
        page_count=1,
    )


def extract_uploaded_resume(
    file_name: str,
    file_bytes: bytes,
    max_upload_bytes: int,
) -> ExtractedDocument:
    """Validate and extract text from an uploaded PDF or DOCX resume."""
    ext = validate_upload_metadata(file_name, file_bytes, max_upload_bytes)
    if ext == ".pdf":
        return extract_pdf_text(file_bytes, file_name=file_name)
    return extract_docx_text(file_bytes, file_name=file_name)


def extract_pasted_resume(text: str) -> ExtractedDocument:
    """Validate and wrap pasted plain-text resume input."""
    cleaned = (text or "").strip()
    if not cleaned:
        raise DocumentValidationError("Please upload a resume file or paste your resume text.")
    return ExtractedDocument(
        raw_text=cleaned,
        source_type="text",
        file_name=None,
        page_count=1,
    )
