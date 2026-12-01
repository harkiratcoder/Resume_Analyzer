"""Tests for PDF, DOCX, and pasted-text document parsing."""

from __future__ import annotations

import io

import docx
import pymupdf
import pytest

from resume_analyzer.file_parser import (
    DocumentValidationError,
    extract_pasted_resume,
    extract_uploaded_resume,
)


def _make_pdf_bytes(text: str | None = None, add_dummy_image: bool = False) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    if add_dummy_image:
        # Insert a 10x10 solid pixmap to simulate an image-only / scanned PDF page.
        pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 10, 10), False)
        pix.set_rect(pix.irect, (200, 200, 200))
        page.insert_image(pymupdf.Rect(50, 50, 150, 150), pixmap=pix)
    data = doc.tobytes()
    doc.close()
    return data


def _make_docx_bytes(paragraphs: list[str], table_rows: list[list[str]] | None = None) -> bytes:
    document = docx.Document()
    for p in paragraphs:
        document.add_paragraph(p)
    if table_rows:
        table = document.add_table(rows=len(table_rows), cols=len(table_rows[0]))
        for r_idx, row in enumerate(table_rows):
            for c_idx, val in enumerate(row):
                table.cell(r_idx, c_idx).text = val
    buf = io.BytesIO()
    document.save(buf)
    return buf.getvalue()


def test_extract_valid_pdf():
    pdf_bytes = _make_pdf_bytes("Alex Rivera\nSoftware Engineer\nPython, FastAPI, SQL")
    result = extract_uploaded_resume("resume.pdf", pdf_bytes, max_upload_bytes=5 * 1024 * 1024)
    assert result.source_type == "pdf"
    assert result.file_name == "resume.pdf"
    assert "Alex Rivera" in result.raw_text
    assert not result.is_likely_scanned


def test_extract_scanned_image_only_pdf_raises():
    pdf_bytes = _make_pdf_bytes(text=None, add_dummy_image=True)
    with pytest.raises(DocumentValidationError, match="scanned or image-only PDF"):
        extract_uploaded_resume("scanned.pdf", pdf_bytes, max_upload_bytes=5 * 1024 * 1024)


def test_extract_low_text_with_image_warns():
    pdf_bytes = _make_pdf_bytes(text="Short", add_dummy_image=True)
    result = extract_uploaded_resume("partial_scan.pdf", pdf_bytes, max_upload_bytes=5 * 1024 * 1024)
    assert result.is_likely_scanned is True
    assert len(result.warnings) == 1
    assert "OCR" in result.warnings[0]


def test_extract_valid_docx_with_table():
    docx_bytes = _make_docx_bytes(
        ["Jordan Lee", "Experience: Built Python microservices."],
        table_rows=[["Skill", "Level"], ["Python", "Advanced"]],
    )
    result = extract_uploaded_resume("resume.docx", docx_bytes, max_upload_bytes=5 * 1024 * 1024)
    assert result.source_type == "docx"
    assert "Jordan Lee" in result.raw_text
    assert "Python | Advanced" in result.raw_text


def test_extract_pasted_resume_valid_and_empty():
    ok = extract_pasted_resume("  Jane Doe\nPython Developer  ")
    assert ok.source_type == "text"
    assert ok.raw_text.startswith("Jane Doe")

    with pytest.raises(DocumentValidationError):
        extract_pasted_resume("   ")
