"""Tests for upload validation, corrupt/encrypted files, and text sufficiency checks."""

from __future__ import annotations

import pymupdf
import pytest

from resume_analyzer.file_parser import DocumentValidationError, extract_uploaded_resume
from resume_analyzer.text_preprocessor import (
    normalize_text,
    validate_jd_text,
    validate_resume_text_sufficiency,
)


def test_rejects_unsupported_extension():
    with pytest.raises(DocumentValidationError, match="Unsupported file type"):
        extract_uploaded_resume("resume.exe", b"binary", max_upload_bytes=1024 * 1024)


def test_rejects_empty_file():
    with pytest.raises(DocumentValidationError, match="empty"):
        extract_uploaded_resume("empty.pdf", b"", max_upload_bytes=1024 * 1024)


def test_rejects_oversized_file():
    with pytest.raises(DocumentValidationError, match="maximum allowed size"):
        extract_uploaded_resume("big.pdf", b"x" * 2048, max_upload_bytes=1024)


def test_rejects_corrupt_pdf_and_docx():
    with pytest.raises(DocumentValidationError, match="corrupted"):
        extract_uploaded_resume("bad.pdf", b"not-a-pdf", max_upload_bytes=1024 * 1024)

    with pytest.raises(DocumentValidationError, match="corrupted"):
        extract_uploaded_resume("bad.docx", b"not-a-docx", max_upload_bytes=1024 * 1024)


def test_rejects_encrypted_pdf():
    doc = pymupdf.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Secret Resume")
    encrypted_bytes = doc.tobytes(
        encryption=pymupdf.PDF_ENCRYPT_AES_256,
        owner_pw="owner123",
        user_pw="user123",
    )
    doc.close()

    with pytest.raises(DocumentValidationError, match="password-protected or encrypted"):
        extract_uploaded_resume("locked.pdf", encrypted_bytes, max_upload_bytes=1024 * 1024)


def test_text_sufficiency_validation():
    with pytest.raises(ValueError, match="too short"):
        validate_resume_text_sufficiency("Short text", min_chars=80)

    assert validate_jd_text("   ", min_chars=40) is None
    with pytest.raises(ValueError, match="job description is too short"):
        validate_jd_text("Need Python dev", min_chars=40)

    normalized = normalize_text("•  Built API\r\n\r\n\r\n*  Wrote tests")
    assert normalized == "- Built API\n\n- Wrote tests"
