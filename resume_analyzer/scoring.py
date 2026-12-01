"""Indicative Resume-JD compatibility scoring rubric and calculation logic."""

from __future__ import annotations

from resume_analyzer.schemas import LLMScoreInputs, ScoreBreakdown

RUBRIC_WEIGHTS: dict[str, float] = {
    "required_skill_coverage": 0.45,
    "responsibility_alignment": 0.25,
    "role_specific_keywords": 0.15,
    "resume_structure_readability": 0.15,
}

INDICATIVE_SCORE_DISCLAIMER = (
    "Indicative Resume-JD Match is an approximate, model-assisted estimate based on "
    "the published rubric (45% required-skill coverage, 25% responsibility alignment, "
    "15% role-specific keywords, 15% structure/readability). It is NOT an official ATS "
    "score and does NOT predict interview selection."
)


def _clamp_score(value: float) -> float:
    return round(max(0.0, min(100.0, float(value))), 1)


def compute_indicative_score(
    has_jd: bool,
    score_inputs: LLMScoreInputs | None,
    has_sufficient_text: bool = True,
) -> ScoreBreakdown:
    """Compute the weighted indicative match score or return an explicit unavailable state."""
    if not has_jd:
        return ScoreBreakdown(
            available=False,
            overall_score=None,
            status_label="No job description provided",
            disclaimer=INDICATIVE_SCORE_DISCLAIMER,
        )

    if not has_sufficient_text or score_inputs is None:
        return ScoreBreakdown(
            available=False,
            overall_score=None,
            status_label="Not enough information to score",
            reasoning=(
                "A compatibility score requires a job description and sufficient "
                "structured evidence from both documents."
            ),
            disclaimer=INDICATIVE_SCORE_DISCLAIMER,
        )

    skill_cov = _clamp_score(score_inputs.required_skill_coverage)
    resp_align = _clamp_score(score_inputs.responsibility_alignment)
    keywords = _clamp_score(score_inputs.role_specific_keywords)
    structure = _clamp_score(score_inputs.resume_structure_readability)

    weighted = (
        skill_cov * RUBRIC_WEIGHTS["required_skill_coverage"]
        + resp_align * RUBRIC_WEIGHTS["responsibility_alignment"]
        + keywords * RUBRIC_WEIGHTS["role_specific_keywords"]
        + structure * RUBRIC_WEIGHTS["resume_structure_readability"]
    )

    return ScoreBreakdown(
        available=True,
        overall_score=round(weighted, 1),
        status_label="Indicative Resume-JD Match",
        required_skill_coverage=skill_cov,
        responsibility_alignment=resp_align,
        role_specific_keywords=keywords,
        resume_structure_readability=structure,
        reasoning=score_inputs.reasoning.strip(),
        disclaimer=INDICATIVE_SCORE_DISCLAIMER,
    )
