"""Pydantic schemas for structured LLM output and application analysis results."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, field_validator


class SkillCategory(BaseModel):
    """Skills grouped into a logical category."""

    category: str = Field(..., min_length=1, description="Category name, e.g. Programming Languages.")
    skills: list[str] = Field(default_factory=list, description="Skills observed in the resume.")


class StrengthItem(BaseModel):
    """A candidate strength backed by specific evidence from the resume."""

    point: str = Field(..., min_length=1)
    evidence: str = Field(..., min_length=1, description="Verbatim or closely paraphrased resume evidence.")


class ImprovementArea(BaseModel):
    """A weak or unclear area with context and an actionable recommendation."""

    area: str = Field(..., min_length=1)
    context: str = Field(..., min_length=1)
    recommendation: str = Field(..., min_length=1)


class DetectedSection(BaseModel):
    """A resume section detected in the extracted text and brief feedback."""

    section_name: str = Field(..., min_length=1)
    status: Literal["detected", "weak_or_unclear", "not_clearly_detected"] = "detected"
    feedback: str = Field(..., min_length=1)


class MatchedSkill(BaseModel):
    """A JD requirement matched by resume evidence."""

    skill: str = Field(..., min_length=1)
    resume_evidence: str = Field(..., min_length=1)


class PartialSkill(BaseModel):
    """A JD requirement only partially evidenced in the resume."""

    skill: str = Field(..., min_length=1)
    explanation: str = Field(..., min_length=1)


class ResponsibilityAlignmentItem(BaseModel):
    """Comparison of a JD responsibility against resume experience."""

    jd_responsibility: str = Field(..., min_length=1)
    alignment_level: Literal["strong", "partial", "not_found"]
    evidence_or_gap: str = Field(..., min_length=1)


class BulletRewrite(BaseModel):
    """A truthful, evidence-preserving bullet rewrite suggestion."""

    original_bullet: str = Field(..., min_length=1)
    improved_bullet: str = Field(..., min_length=1)
    factuality_note: str = Field(
        ...,
        min_length=1,
        description="Explains what was preserved and what placeholder/metric the user must verify.",
    )


class LLMScoreInputs(BaseModel):
    """Sub-scores (0-100) produced by the model from evidence, combined by the scoring module."""

    required_skill_coverage: float = Field(..., ge=0.0, le=100.0)
    responsibility_alignment: float = Field(..., ge=0.0, le=100.0)
    role_specific_keywords: float = Field(..., ge=0.0, le=100.0)
    resume_structure_readability: float = Field(..., ge=0.0, le=100.0)
    reasoning: str = Field(default="")

    @field_validator(
        "required_skill_coverage",
        "responsibility_alignment",
        "role_specific_keywords",
        "resume_structure_readability",
    )
    @classmethod
    def round_component(cls, value: float) -> float:
        return round(float(value), 2)


class ResumeAnalysisLLMResponse(BaseModel):
    """Structured response schema requested from the LLM provider."""

    resume_summary: str = Field(..., min_length=1)
    detected_sections: list[DetectedSection] = Field(default_factory=list)
    skills: list[SkillCategory] = Field(default_factory=list)
    strengths: list[StrengthItem] = Field(default_factory=list)
    improvement_areas: list[ImprovementArea] = Field(default_factory=list)
    formatting_readability_notes: list[str] = Field(default_factory=list)

    # JD-specific fields (expected to be empty in resume-only mode)
    jd_requirements: list[str] = Field(default_factory=list)
    matched_skills: list[MatchedSkill] = Field(default_factory=list)
    partially_matched_skills: list[PartialSkill] = Field(default_factory=list)
    missing_or_unverified_skills: list[str] = Field(default_factory=list)
    responsibility_alignment: list[ResponsibilityAlignmentItem] = Field(default_factory=list)
    keyword_suggestions: list[str] = Field(default_factory=list)

    bullet_rewrites: list[BulletRewrite] = Field(default_factory=list)
    score_components: LLMScoreInputs | None = None
    limitations_and_disclaimer: str = Field(
        default=(
            "This analysis is AI-generated career-coaching guidance. "
            "Verify all facts and recommendations before updating your resume."
        )
    )


class ScoreBreakdown(BaseModel):
    """Deterministic indicative score computed by `resume_analyzer.scoring`."""

    available: bool
    overall_score: float | None = Field(default=None, ge=0.0, le=100.0)
    status_label: str
    required_skill_coverage: float | None = Field(default=None, ge=0.0, le=100.0)
    responsibility_alignment: float | None = Field(default=None, ge=0.0, le=100.0)
    role_specific_keywords: float | None = Field(default=None, ge=0.0, le=100.0)
    resume_structure_readability: float | None = Field(default=None, ge=0.0, le=100.0)
    reasoning: str = ""
    disclaimer: str


class AnalysisReport(BaseModel):
    """Complete application-level analysis result rendered in the UI and exported."""

    mode: Literal["resume_only", "resume_with_jd"]
    is_demo: bool = False
    demo_banner: str | None = None
    source_type: Literal["pdf", "docx", "text", "demo"] = "text"
    file_name: str | None = None
    redaction_applied: bool = False
    redaction_summary: str | None = None
    extraction_warnings: list[str] = Field(default_factory=list)
    analysis: ResumeAnalysisLLMResponse
    score: ScoreBreakdown
