"""Tests for the indicative Resume-JD scoring module."""

from __future__ import annotations

import pytest

from resume_analyzer.schemas import LLMScoreInputs
from resume_analyzer.scoring import RUBRIC_WEIGHTS, compute_indicative_score


def test_rubric_weights_sum_to_one():
    assert pytest.approx(sum(RUBRIC_WEIGHTS.values()), rel=1e-6) == 1.0
    assert RUBRIC_WEIGHTS["required_skill_coverage"] == 0.45
    assert RUBRIC_WEIGHTS["responsibility_alignment"] == 0.25
    assert RUBRIC_WEIGHTS["role_specific_keywords"] == 0.15
    assert RUBRIC_WEIGHTS["resume_structure_readability"] == 0.15


def test_no_jd_returns_unavailable_score():
    inputs = LLMScoreInputs(
        required_skill_coverage=90,
        responsibility_alignment=80,
        role_specific_keywords=70,
        resume_structure_readability=85,
    )
    result = compute_indicative_score(has_jd=False, score_inputs=inputs)
    assert result.available is False
    assert result.overall_score is None
    assert "No job description" in result.status_label


def test_insufficient_text_returns_not_enough_info():
    result = compute_indicative_score(has_jd=True, score_inputs=None, has_sufficient_text=False)
    assert result.available is False
    assert result.overall_score is None
    assert result.status_label == "Not enough information to score"


def test_weighted_score_calculation():
    inputs = LLMScoreInputs(
        required_skill_coverage=80.0,
        responsibility_alignment=60.0,
        role_specific_keywords=100.0,
        resume_structure_readability=40.0,
        reasoning="Strong Python skills, moderate domain alignment.",
    )
    # 80*0.45 + 60*0.25 + 100*0.15 + 40*0.15 = 36 + 15 + 15 + 6 = 72.0
    result = compute_indicative_score(has_jd=True, score_inputs=inputs, has_sufficient_text=True)
    assert result.available is True
    assert result.overall_score == 72.0
    assert result.status_label == "Indicative Resume-JD Match"
    assert "NOT an official ATS score" in result.disclaimer
