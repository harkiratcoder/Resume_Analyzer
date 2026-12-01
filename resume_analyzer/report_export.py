"""JSON and PDF report export utilities."""

from __future__ import annotations

import io
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from resume_analyzer.schemas import AnalysisReport

_UNICODE_FALLBACK_TRANSLATIONS = str.maketrans(
    {
        "\u2014": "--",  # em dash
        "\u2013": "-",   # en dash
        "\u2022": "-",   # bullet
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2192": "->",
        "\u00a0": " ",
    }
)


def _resolve_pdf_fonts() -> tuple[str, str, bool]:
    """Register a Unicode-capable TTF font when available; otherwise fall back to Helvetica."""
    regular_candidates = [
        Path(r"C:\Windows\Fonts\arial.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
    ]
    bold_candidates = [
        Path(r"C:\Windows\Fonts\arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for reg, bold in zip(regular_candidates, bold_candidates):
        if reg.exists() and bold.exists():
            try:
                if "AppUnicode" not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont("AppUnicode", str(reg)))
                if "AppUnicode-Bold" not in pdfmetrics.getRegisteredFontNames():
                    pdfmetrics.registerFont(TTFont("AppUnicode-Bold", str(bold)))
                return "AppUnicode", "AppUnicode-Bold", True
            except (OSError, ValueError, RuntimeError):
                continue
    return "Helvetica", "Helvetica-Bold", False


def export_report_json(report: AnalysisReport) -> str:
    """Serialize the analysis report to formatted JSON without secrets or server paths."""
    sanitized = report.model_copy(
        update={
            "file_name": Path(report.file_name).name if report.file_name else None,
        }
    )
    return sanitized.model_dump_json(indent=2)


def _p(text: str, style: ParagraphStyle, unicode_font: bool = True) -> Paragraph:
    cleaned = text or ""
    if not unicode_font:
        cleaned = cleaned.translate(_UNICODE_FALLBACK_TRANSLATIONS)
        cleaned = cleaned.encode("latin-1", errors="replace").decode("latin-1")
    return Paragraph(escape(cleaned).replace("\n", "<br/>"), style)


def export_report_pdf(report: AnalysisReport) -> bytes:
    """Render a clean, readable PDF report using ReportLab."""
    font_regular, font_bold, has_unicode_font = _resolve_pdf_fonts()
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title="AI Resume Analyzer Report",
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName=font_bold,
        fontSize=18,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=8,
    )
    h2_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName=font_bold,
        fontSize=13,
        textColor=colors.HexColor("#1E3A8A"),
        spaceBefore=12,
        spaceAfter=5,
    )
    body_style = ParagraphStyle(
        "BodyTextClean",
        parent=styles["BodyText"],
        fontName=font_regular,
        fontSize=9.5,
        leading=13.5,
        textColor=colors.HexColor("#1F2937"),
        spaceAfter=4,
    )
    muted_style = ParagraphStyle(
        "MutedNote",
        parent=styles["BodyText"],
        fontName=font_regular,
        fontSize=8.5,
        leading=12,
        textColor=colors.HexColor("#4B5563"),
        spaceAfter=6,
    )
    banner_style = ParagraphStyle(
        "DemoBanner",
        parent=styles["BodyText"],
        fontName=font_bold,
        fontSize=10,
        textColor=colors.HexColor("#991B1B"),
        backColor=colors.HexColor("#FEE2E2"),
        borderPadding=6,
        spaceAfter=10,
    )

    def p(text: str, style: ParagraphStyle) -> Paragraph:
        return _p(text, style, unicode_font=has_unicode_font)

    story: list[object] = []

    if report.is_demo and report.demo_banner:
        story.append(p(report.demo_banner, banner_style))

    story.append(p("AI Resume Analyzer — Feedback Report", title_style))

    mode_label = (
        "Resume + Job Description Match"
        if report.mode == "resume_with_jd"
        else "Resume-Only Review"
    )
    meta_parts = [f"Mode: {mode_label}", f"Source: {report.source_type.upper()}"]
    if report.file_name:
        meta_parts.append(f"Document: {Path(report.file_name).name}")
    if report.redaction_applied:
        meta_parts.append("Contact redaction: Enabled")
    story.append(p(" | ".join(meta_parts), muted_style))

    # Indicative Score (only when JD mode)
    if report.mode == "resume_with_jd":
        story.append(p("Indicative Resume–JD Match", h2_style))
        if report.score.available and report.score.overall_score is not None:
            story.append(
                _p(
                    f"Overall Indicative Score: {report.score.overall_score:.1f} / 100",
                    body_style,
                )
            )
            table_data = [
                ["Component", "Weight", "Score (0-100)"],
                [
                    "Required-Skill Coverage",
                    "45%",
                    f"{report.score.required_skill_coverage:.1f}",
                ],
                [
                    "Responsibility Alignment",
                    "25%",
                    f"{report.score.responsibility_alignment:.1f}",
                ],
                [
                    "Role-Specific Keywords",
                    "15%",
                    f"{report.score.role_specific_keywords:.1f}",
                ],
                [
                    "Resume Structure & Readability",
                    "15%",
                    f"{report.score.resume_structure_readability:.1f}",
                ],
            ]
            table = Table(table_data, colWidths=[3.4 * inch, 1.2 * inch, 1.5 * inch])
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EFF6FF")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#1E3A8A")),
                        ("FONTNAME", (0, 0), (-1, 0), font_bold),
                        ("FONTNAME", (0, 1), (-1, -1), font_regular),
                        ("FONTSIZE", (0, 0), (-1, -1), 9),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            story.append(table)
            story.append(Spacer(1, 6))
            if report.score.reasoning:
                story.append(p(f"Reasoning: {report.score.reasoning}", body_style))
        else:
            story.append(p(report.score.status_label, body_style))
        story.append(p(report.score.disclaimer, muted_style))

    analysis = report.analysis

    # Summary
    story.append(p("Profile Summary", h2_style))
    story.append(p(analysis.resume_summary, body_style))

    # Skills
    if analysis.skills:
        story.append(p("Categorized Skills", h2_style))
        for cat in analysis.skills:
            skills_joined = ", ".join(cat.skills) if cat.skills else "None listed"
            story.append(p(f"- {cat.category}: {skills_joined}", body_style))

    # Detected Sections
    if analysis.detected_sections:
        story.append(p("Section Feedback", h2_style))
        for sec in analysis.detected_sections:
            story.append(
                _p(
                    f"- {sec.section_name} [{sec.status.replace('_', ' ')}]: {sec.feedback}",
                    body_style,
                )
            )

    # Strengths
    if analysis.strengths:
        story.append(p("Strengths (Evidence-Based)", h2_style))
        for item in analysis.strengths:
            story.append(p(f"- {item.point} — Evidence: {item.evidence}", body_style))

    # Improvement Areas
    if analysis.improvement_areas:
        story.append(p("Improvement Areas & Recommendations", h2_style))
        for item in analysis.improvement_areas:
            story.append(
                _p(
                    f"- {item.area}: {item.context} Recommendation: {item.recommendation}",
                    body_style,
                )
            )

    # JD Matching Details
    if report.mode == "resume_with_jd":
        if analysis.matched_skills:
            story.append(p("Matched Skills", h2_style))
            for m in analysis.matched_skills:
                story.append(p(f"- {m.skill}: {m.resume_evidence}", body_style))

        if analysis.partially_matched_skills:
            story.append(p("Partially Evidenced Skills", h2_style))
            for pm in analysis.partially_matched_skills:
                story.append(p(f"- {pm.skill}: {pm.explanation}", body_style))

        if analysis.missing_or_unverified_skills:
            story.append(p("Missing or Unverified Skills", h2_style))
            for ms in analysis.missing_or_unverified_skills:
                story.append(p(f"- {ms}", body_style))

        if analysis.responsibility_alignment:
            story.append(p("Responsibility Alignment", h2_style))
            for ra in analysis.responsibility_alignment:
                story.append(
                    _p(
                        f"- [{ra.alignment_level.upper()}] {ra.jd_responsibility}: {ra.evidence_or_gap}",
                        body_style,
                    )
                )

        if analysis.keyword_suggestions:
            story.append(p("Relevant Keyword Suggestions", h2_style))
            story.append(p(", ".join(analysis.keyword_suggestions), body_style))

    # Bullet Rewrites
    if analysis.bullet_rewrites:
        story.append(p("Truthful Bullet Improvements", h2_style))
        for idx, b in enumerate(analysis.bullet_rewrites, start=1):
            story.append(p(f"{idx}. Original: {b.original_bullet}", body_style))
            story.append(p(f"   Suggested: {b.improved_bullet}", body_style))
            story.append(p(f"   Note: {b.factuality_note}", muted_style))

    # Disclaimer
    story.append(p("Guidance & Limitations", h2_style))
    story.append(p(analysis.limitations_and_disclaimer, muted_style))
    story.append(
        _p(
            "Note: This report is AI-generated career-coaching guidance and should be reviewed carefully by the candidate.",
            muted_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()
