"""Synthetic demo mode outputs explicitly labelled as non-real demo data."""

from __future__ import annotations

from resume_analyzer.schemas import (
    AnalysisReport,
    BulletRewrite,
    DetectedSection,
    ImprovementArea,
    LLMScoreInputs,
    MatchedSkill,
    PartialSkill,
    ResponsibilityAlignmentItem,
    ResumeAnalysisLLMResponse,
    SkillCategory,
    StrengthItem,
)
from resume_analyzer.scoring import compute_indicative_score

DEMO_BANNER = "DEMO DATA — NOT A REAL RESUME ANALYSIS"


def build_demo_report(include_jd: bool = True) -> AnalysisReport:
    """Return a synthetic, clearly labelled demo report for UI exploration without an API key."""
    score_inputs = (
        LLMScoreInputs(
            required_skill_coverage=74.0,
            responsibility_alignment=70.0,
            role_specific_keywords=65.0,
            resume_structure_readability=82.0,
            reasoning=(
                "Synthetic demo profile shows strong Python, SQL, and REST API foundations, "
                "with partial evidence for Docker and cloud deployment, and no evidence of Kubernetes."
            ),
        )
        if include_jd
        else None
    )

    llm_response = ResumeAnalysisLLMResponse(
        resume_summary=(
            "Synthetic candidate profile: Recent Computer Science graduate with internship and "
            "academic project experience building Python backend services, SQL data pipelines, "
            "and REST APIs."
        ),
        detected_sections=[
            DetectedSection(
                section_name="Education",
                status="detected",
                feedback="Degree, university, and graduation year are clearly presented.",
            ),
            DetectedSection(
                section_name="Experience",
                status="detected",
                feedback="Includes one software engineering internship with concrete technical tools.",
            ),
            DetectedSection(
                section_name="Projects",
                status="detected",
                feedback="Two relevant backend/data projects; bullets could better highlight measurable impact.",
            ),
            DetectedSection(
                section_name="Certifications",
                status="not_clearly_detected",
                feedback="Not clearly detected in the extracted text; omit if none are held.",
            ),
        ],
        skills=[
            SkillCategory(category="Languages", skills=["Python", "SQL", "JavaScript"]),
            SkillCategory(category="Backend & APIs", skills=["FastAPI", "Flask", "REST APIs"]),
            SkillCategory(category="Databases & Tools", skills=["PostgreSQL", "Git", "Docker (basic)"]),
        ],
        strengths=[
            StrengthItem(
                point="Hands-on Python API development",
                evidence="Built a FastAPI service during internship to validate and ingest CSV records.",
            ),
            StrengthItem(
                point="Relational database experience",
                evidence="Designed PostgreSQL schemas and wrote SQL queries for course capstone project.",
            ),
        ],
        improvement_areas=[
            ImprovementArea(
                area="Impact quantification",
                context="Several experience bullets describe tasks without showing scale or outcomes.",
                recommendation="Add verified latency, throughput, or time-saved figures where available.",
            ),
            ImprovementArea(
                area="Testing & CI/CD visibility",
                context="Unit testing is mentioned only briefly in project descriptions.",
                recommendation="Clarify which testing frameworks (e.g., pytest) were genuinely used.",
            ),
        ],
        formatting_readability_notes=[
            "Extracted text has clean section headings and consistent bullet markers.",
            "Keep technical skills grouped by category to aid quick scanning.",
        ],
        jd_requirements=(
            [
                "Python backend development (FastAPI or Django)",
                "SQL and relational database design",
                "Automated testing with pytest",
                "Docker containerization",
                "Kubernetes deployment experience",
            ]
            if include_jd
            else []
        ),
        matched_skills=(
            [
                MatchedSkill(
                    skill="Python & FastAPI",
                    resume_evidence="Built a FastAPI service during internship to validate and ingest CSV records.",
                ),
                MatchedSkill(
                    skill="SQL & Relational Databases",
                    resume_evidence="Designed PostgreSQL schemas and wrote SQL queries for capstone project.",
                ),
            ]
            if include_jd
            else []
        ),
        partially_matched_skills=(
            [
                PartialSkill(
                    skill="Docker",
                    explanation="Listed under tools, but no specific project or internship bullet describes containerizing an app.",
                ),
                PartialSkill(
                    skill="Automated Testing",
                    explanation="Mentions writing tests, though specific coverage or pytest usage is not detailed.",
                ),
            ]
            if include_jd
            else []
        ),
        missing_or_unverified_skills=(
            [
                "Kubernetes (not found in resume; only add if genuinely learned/used)",
                "CI/CD pipelines (not clearly evidenced in extracted text)",
            ]
            if include_jd
            else []
        ),
        responsibility_alignment=(
            [
                ResponsibilityAlignmentItem(
                    jd_responsibility="Develop and maintain Python REST APIs",
                    alignment_level="strong",
                    evidence_or_gap="Supported by FastAPI internship work and backend project.",
                ),
                ResponsibilityAlignmentItem(
                    jd_responsibility="Containerize services and manage Kubernetes deployments",
                    alignment_level="partial",
                    evidence_or_gap="Docker is listed in skills, but Kubernetes is not evidenced.",
                ),
            ]
            if include_jd
            else []
        ),
        keyword_suggestions=(
            [
                "RESTful API validation",
                "pytest",
                "Docker Compose",
                "Database indexing",
            ]
            if include_jd
            else []
        ),
        bullet_rewrites=[
            BulletRewrite(
                original_bullet="Worked on backend API in Python for uploading CSV files.",
                improved_bullet=(
                    "Developed a Python FastAPI endpoint to validate and ingest CSV uploads, "
                    "reducing manual data checks by [add a verified metric, if available]."
                ),
                factuality_note=(
                    "Preserves Python, FastAPI, and CSV ingestion from the original context; "
                    "add a verified time-saved or volume metric only if you can substantiate it."
                ),
            ),
            BulletRewrite(
                original_bullet="Made SQL queries for student project database.",
                improved_bullet=(
                    "Designed PostgreSQL tables and wrote SQL queries to support core application "
                    "workflows across [add verified scope or dataset size, if available]."
                ),
                factuality_note=(
                    "Preserves PostgreSQL and SQL query work without inventing scale numbers."
                ),
            ),
        ],
        score_components=score_inputs,
        limitations_and_disclaimer=(
            f"{DEMO_BANNER}. This output is synthetic sample data for previewing the UI "
            "and does not analyze any uploaded resume."
        ),
    )

    score = compute_indicative_score(
        has_jd=include_jd,
        score_inputs=score_inputs,
        has_sufficient_text=True,
    )

    return AnalysisReport(
        mode="resume_with_jd" if include_jd else "resume_only",
        is_demo=True,
        demo_banner=DEMO_BANNER,
        source_type="demo",
        file_name="synthetic_demo_profile.txt",
        redaction_applied=False,
        redaction_summary=None,
        extraction_warnings=[],
        analysis=llm_response,
        score=score,
    )
