"""Text normalization, sufficiency validation, and optional contact redaction."""

from __future__ import annotations

import re
from dataclasses import dataclass

_EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"
)
# Matches common international and US/India phone number formats while avoiding 4-digit years.
_PHONE_PATTERN = re.compile(
    r"(?<!\w)(?:\+?\d{1,3}[\s.\-]?)?(?:\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}|\d{5}[\s.\-]?\d{5})(?!\w)"
)
_BULLET_PREFIX_PATTERN = re.compile(r"^[\u2022\u2023\u25E6\u2043\u2219\-\*]+\s*")


@dataclass(frozen=True)
class RedactionResult:
    """Result of optional basic contact-detail redaction."""

    text: str
    emails_redacted: int
    phones_redacted: int

    @property
    def total_redacted(self) -> int:
        return self.emails_redacted + self.phones_redacted


def normalize_text(text: str) -> str:
    """Normalize line endings and excessive whitespace while preserving headings and bullets."""
    if not text:
        return ""

    standardized = text.replace("\r\n", "\n").replace("\r", "\n")
    normalized_lines: list[str] = []
    blank_streak = 0

    for raw_line in standardized.split("\n"):
        # Collapse internal tabs/multiple spaces without destroying line structure.
        line = re.sub(r"[ \t]+", " ", raw_line).strip()
        if not line:
            blank_streak += 1
            if blank_streak <= 1 and normalized_lines:
                normalized_lines.append("")
            continue

        blank_streak = 0
        if _BULLET_PREFIX_PATTERN.match(line):
            line = _BULLET_PREFIX_PATTERN.sub("- ", line, count=1)
        normalized_lines.append(line)

    return "\n".join(normalized_lines).strip()


def redact_contact_details(text: str) -> RedactionResult:
    """Redact common email addresses and phone numbers before sending text to an LLM."""
    if not text:
        return RedactionResult(text="", emails_redacted=0, phones_redacted=0)

    text_after_emails, email_count = _EMAIL_PATTERN.subn("[REDACTED_EMAIL]", text)
    text_after_phones, phone_count = _PHONE_PATTERN.subn(
        "[REDACTED_PHONE]", text_after_emails
    )
    return RedactionResult(
        text=text_after_phones,
        emails_redacted=email_count,
        phones_redacted=phone_count,
    )


def validate_resume_text_sufficiency(text: str, min_chars: int) -> None:
    """Ensure the normalized resume text contains enough content to analyze."""
    cleaned = normalize_text(text)
    if len(cleaned) < min_chars:
        raise ValueError(
            f"Resume text is too short to analyze reliably (got {len(cleaned)} characters; "
            f"please provide at least {min_chars} characters)."
        )


def validate_jd_text(jd_text: str | None, min_chars: int) -> str | None:
    """Validate optional job description text. Returns normalized text or None if omitted."""
    if jd_text is None:
        return None
    cleaned = normalize_text(jd_text)
    if not cleaned:
        return None
    if len(cleaned) < min_chars:
        raise ValueError(
            f"The provided job description is too short to match reliably (got {len(cleaned)} characters; "
            f"please paste at least {min_chars} characters or clear the job description box for a resume-only review)."
        )
    return cleaned
