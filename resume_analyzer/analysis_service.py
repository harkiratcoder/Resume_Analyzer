"""Orchestration service connecting extraction, redaction, LLM analysis, and scoring."""

from __future__ import annotations

import re

from resume_analyzer.config import AppConfig
from resume_analyzer.demo_data import build_demo_report
from resume_analyzer.file_parser import ExtractedDocument
from resume_analyzer.llm_client import GeminiClient, LLMClient
from resume_analyzer.prompts import (
    SYSTEM_INSTRUCTION,
    build_resume_only_prompt,
    build_resume_with_jd_prompt,
)
from resume_analyzer.schemas import (
    AnalysisReport,
    BulletRewrite,
    ResumeAnalysisLLMResponse,
)
from resume_analyzer.scoring import compute_indicative_score
from resume_analyzer.text_preprocessor import (
    normalize_text,
    redact_contact_details,
    validate_jd_text,
    validate_resume_text_sufficiency,
)

_NUMBER_TOKEN_RE = re.compile(r"\b\d+(?:[.,]\d+)?%?(?=\W|$)")


def _flag_unverified_bullet_metrics(
    rewrites: list[BulletRewrite],
    source_resume_text: str,
) -> list[BulletRewrite]:
    """Flag any numeric/metric tokens in a rewrite that do not appear in the original bullet or resume."""
    resume_numbers = set(_NUMBER_TOKEN_RE.findall(source_resume_text))
    checked: list[BulletRewrite] = []
    for item in rewrites:
        orig_numbers = set(_NUMBER_TOKEN_RE.findall(item.original_bullet))
        new_numbers = set(_NUMBER_TOKEN_RE.findall(item.improved_bullet))
        unverified = sorted(new_numbers - orig_numbers - resume_numbers)
        if unverified:
            warning = (
                f" [Check: verify new numeric value(s) {', '.join(unverified)} against your actual experience.]"
            )
            note = item.factuality_note.rstrip()
            if warning.strip() not in note:
                note = f"{note}{warning}"
            checked.append(item.model_copy(update={"factuality_note": note}))
        else:
            checked.append(item)
    return checked


def _enforce_resume_only_invariants(
    response: ResumeAnalysisLLMResponse,
) -> ResumeAnalysisLLMResponse:
    """Ensure JD-specific fields and score components are cleared when no JD was supplied."""
    return response.model_copy(
        update={
            "jd_requirements": [],
            "matched_skills": [],
            "partially_matched_skills": [],
            "missing_or_unverified_skills": [],
            "responsibility_alignment": [],
            "keyword_suggestions": [],
            "score_components": None,
        }
    )


def run_demo_analysis(include_jd: bool = True) -> AnalysisReport:
    """Return an explicitly labelled synthetic demo report."""
    return build_demo_report(include_jd=include_jd)


def analyze_resume(
    document: ExtractedDocument,
    jd_text: str | None,
    config: AppConfig,
    redact_contacts: bool = False,
    llm_client: LLMClient | None = None,
) -> AnalysisReport:
    """Validate, preprocess, analyze via LLM, validate schema, and compute indicative score."""
    normalized_resume = normalize_text(document.raw_text)
    validate_resume_text_sufficiency(normalized_resume, min_chars=config.min_resume_chars)

    normalized_jd = validate_jd_text(jd_text, min_chars=config.min_jd_chars)
    has_jd = normalized_jd is not None

    redaction_summary: str | None = None
    resume_for_model = normalized_resume
    jd_for_model = normalized_jd

    if redact_contacts:
        resume_redacted = redact_contact_details(normalized_resume)
        resume_for_model = resume_redacted.text
        emails = resume_redacted.emails_redacted
        phones = resume_redacted.phones_redacted

        if jd_for_model is not None:
            jd_redacted = redact_contact_details(jd_for_model)
            jd_for_model = jd_redacted.text
            emails += jd_redacted.emails_redacted
            phones += jd_redacted.phones_redacted

        redaction_summary = (
            f"Basic redaction applied before AI call ({emails} email(s), {phones} phone number(s) masked). "
            "Automated redaction may be incomplete."
        )

    client = llm_client or GeminiClient(
        api_key=config.gemini_api_key,
        model=config.gemini_model,
        timeout_seconds=config.request_timeout_seconds,
    )

    if has_jd and jd_for_model is not None:
        prompt = build_resume_with_jd_prompt(resume_for_model, jd_for_model)
    else:
        prompt = build_resume_only_prompt(resume_for_model)

    llm_result = client.analyze_structured(
        system_instruction=SYSTEM_INSTRUCTION,
        user_prompt=prompt,
    )

    if not has_jd:
        llm_result = _enforce_resume_only_invariants(llm_result)

    if llm_result.bullet_rewrites:
        llm_result = llm_result.model_copy(
            update={
                "bullet_rewrites": _flag_unverified_bullet_metrics(
                    llm_result.bullet_rewrites,
                    normalized_resume,
                )
            }
        )

    score = compute_indicative_score(
        has_jd=has_jd,
        score_inputs=llm_result.score_components,
        has_sufficient_text=True,
    )

    return AnalysisReport(
        mode="resume_with_jd" if has_jd else "resume_only",
        is_demo=False,
        demo_banner=None,
        source_type=document.source_type,
        file_name=document.file_name,
        redaction_applied=redact_contacts,
        redaction_summary=redaction_summary,
        extraction_warnings=list(document.warnings),
        analysis=llm_result,
        score=score,
    )
