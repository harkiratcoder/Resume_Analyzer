"""Tests for Pydantic response schemas and validation."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from resume_analyzer.schemas import LLMScoreInputs, ResumeAnalysisLLMResponse


def test_valid_minimal_llm_response():
    payload = {
        "resume_summary": "Backend developer with Python and SQL experience.",
        "detected_sections": [],
        "skills": [{"category": "Languages", "skills": ["Python", "SQL"]}],
        "strengths": [
            {"point": "Python APIs", "evidence": "Built FastAPI service in internship."}
        ],
        "improvement_areas": [],
        "bullet_rewrites": [],
    }
    parsed = ResumeAnalysisLLMResponse.model_validate(payload)
    assert parsed.resume_summary.startswith("Backend developer")
    assert parsed.skills[0].skills == ["Python", "SQL"]
    assert parsed.score_components is None


def test_rejects_empty_summary_or_out_of_range_scores():
    with pytest.raises(ValidationError):
        ResumeAnalysisLLMResponse.model_validate({"resume_summary": ""})

    with pytest.raises(ValidationError):
        LLMScoreInputs(
            required_skill_coverage=120.0,
            responsibility_alignment=50.0,
            role_specific_keywords=50.0,
            resume_structure_readability=50.0,
        )
