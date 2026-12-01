"""Tests for basic contact-detail redaction."""

from __future__ import annotations

from resume_analyzer.text_preprocessor import redact_contact_details


def test_redacts_emails_and_phone_numbers():
    sample = (
        "Alex Rivera\n"
        "Email: alex.rivera+dev@example.com | Backup: alex@uni.edu\n"
        "Phone: +1 (555) 234-5678 | Alt: 98765 43210\n"
        "Graduated May 2024 with 3.8 GPA"
    )
    result = redact_contact_details(sample)
    assert result.emails_redacted == 2
    assert result.phones_redacted == 2
    assert "alex.rivera+dev@example.com" not in result.text
    assert "555" not in result.text
    assert "98765" not in result.text
    assert "[REDACTED_EMAIL]" in result.text
    assert "[REDACTED_PHONE]" in result.text
    # Ensure years and GPA are not mistakenly redacted as phone numbers.
    assert "2024" in result.text
    assert "3.8" in result.text
