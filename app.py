"""Streamlit UI for the AI Resume Analyzer MVP."""

from __future__ import annotations

import html

import streamlit as st

from resume_analyzer.analysis_service import analyze_resume, run_demo_analysis
from resume_analyzer.config import AppConfig, load_config
from resume_analyzer.demo_data import DEMO_BANNER
from resume_analyzer.file_parser import (
    DocumentValidationError,
    extract_pasted_resume,
    extract_uploaded_resume,
)
from resume_analyzer.llm_client import LLMProviderError
from resume_analyzer.report_export import export_report_json, export_report_pdf
from resume_analyzer.schemas import AnalysisReport

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 3rem;
        max-width: 1180px;
    }
    .demo-banner {
        background-color: #FEF2F2;
        border: 1px solid #FCA5A5;
        color: #991B1B;
        padding: 0.85rem 1rem;
        border-radius: 0.5rem;
        font-weight: 600;
        margin-bottom: 1rem;
    }
    .privacy-box {
        background-color: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #2563EB;
        padding: 0.85rem 1rem;
        border-radius: 0.45rem;
        font-size: 0.92rem;
        color: #1E293B;
        margin-bottom: 1rem;
    }
    .card-box {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 0.55rem;
        padding: 1rem 1.1rem;
        margin-bottom: 0.85rem;
    }
    .badge {
        display: inline-block;
        padding: 0.18rem 0.55rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        margin-right: 0.35rem;
        margin-bottom: 0.35rem;
    }
    .badge-blue { background: #EFF6FF; color: #1D4ED8; border: 1px solid #BFDBFE; }
    .badge-green { background: #ECFDF5; color: #047857; border: 1px solid #A7F3D0; }
    .badge-amber { background: #FFFBEB; color: #B45309; border: 1px solid #FDE68A; }
    .badge-slate { background: #F1F5F9; color: #334155; border: 1px solid #CBD5E1; }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def _init_session_state() -> None:
    defaults = {
        "analysis_report": None,
        "pasted_resume": "",
        "jd_text": "",
        "uploader_key": 0,
        "demo_mode": False,
        "demo_include_jd": True,
        "redact_contacts": True,
        "last_error": None,
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


def _clear_session() -> None:
    st.session_state["analysis_report"] = None
    st.session_state["pasted_resume"] = ""
    st.session_state["jd_text"] = ""
    st.session_state["last_error"] = None
    st.session_state["uploader_key"] += 1


def _render_setup_screen(config: AppConfig) -> None:
    st.info(
        "**Gemini API key not configured.** Add your key to a local `.env` file or "
        "`.streamlit/secrets.toml`, or turn on **Demo Mode** in the sidebar to explore "
        "the interface with synthetic sample data."
    )
    with st.expander("How to configure GEMINI_API_KEY and GEMINI_MODEL", expanded=True):
        st.markdown(
            f"""
1. Copy `.env.example` to `.env` in the project root.
2. Set `GEMINI_API_KEY` to your Google AI Studio API key.
3. Optionally adjust `GEMINI_MODEL` (currently `{config.gemini_model}`).
4. Restart the Streamlit app.

Alternatively, add `GEMINI_API_KEY` and `GEMINI_MODEL` to `.streamlit/secrets.toml`.
            """.strip()
        )


def _render_score_section(report: AnalysisReport) -> None:
    score = report.score
    if report.mode == "resume_only":
        st.info(
            "Resume-only review mode: no job description was provided, so no JD match score is shown."
        )
        return

    if not score.available or score.overall_score is None:
        st.warning(f"**{score.status_label}** — {score.reasoning or score.disclaimer}")
        return

    col_main, col_c1, col_c2, col_c3, col_c4 = st.columns([1.4, 1, 1, 1, 1])
    col_main.metric("Indicative Resume–JD Match", f"{score.overall_score:.1f} / 100")
    col_c1.metric("Required Skills (45%)", f"{score.required_skill_coverage:.0f}")
    col_c2.metric("Responsibilities (25%)", f"{score.responsibility_alignment:.0f}")
    col_c3.metric("Role Keywords (15%)", f"{score.role_specific_keywords:.0f}")
    col_c4.metric("Readability (15%)", f"{score.resume_structure_readability:.0f}")

    st.progress(min(max(round(score.overall_score), 0), 100))
    if score.reasoning:
        st.caption(f"**Score rationale:** {score.reasoning}")
    st.caption(score.disclaimer)


def _render_results(report: AnalysisReport) -> None:
    if report.is_demo:
        st.markdown(
            f'<div class="demo-banner">{html.escape(DEMO_BANNER)} — Synthetic sample output only. '
            "Uploaded or pasted resumes are not analyzed in Demo Mode.</div>",
            unsafe_allow_html=True,
        )

    for warning in report.extraction_warnings:
        st.warning(warning)

    if report.redaction_summary:
        st.info(report.redaction_summary)

    # Export and reset bar
    dl_col1, dl_col2, dl_col3 = st.columns([1, 1, 1])
    pdf_bytes = export_report_pdf(report)
    json_str = export_report_json(report)

    with dl_col1:
        st.download_button(
            label="Download PDF Report",
            data=pdf_bytes,
            file_name="resume_analysis_report.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with dl_col2:
        st.download_button(
            label="Download JSON Report",
            data=json_str,
            file_name="resume_analysis_report.json",
            mime="application/json",
            use_container_width=True,
        )
    with dl_col3:
        if st.button("Clear / Start Over", use_container_width=True, key="clear_top"):
            _clear_session()
            st.rerun()

    st.divider()

    tab_overview, tab_skills, tab_match, tab_sections, tab_bullets = st.tabs(
        [
            "Overview",
            "Skills & Keywords",
            "Job Match",
            "Section Feedback",
            "Bullet Improvements",
        ]
    )

    analysis = report.analysis

    with tab_overview:
        _render_score_section(report)
        st.subheader("Profile Summary")
        st.write(analysis.resume_summary)

        col_s, col_i = st.columns(2)
        with col_s:
            st.subheader("Strengths (Evidence-Based)")
            if not analysis.strengths:
                st.caption("No specific strengths were extracted.")
            for item in analysis.strengths:
                st.markdown(
                    f"""
<div class="card-box">
  <strong>{html.escape(item.point)}</strong><br/>
  <span style="color:#475569;font-size:0.9rem;">Evidence: {html.escape(item.evidence)}</span>
</div>
                    """,
                    unsafe_allow_html=True,
                )

        with col_i:
            st.subheader("Priority Improvement Areas")
            if not analysis.improvement_areas:
                st.caption("No improvement areas reported.")
            for item in analysis.improvement_areas:
                st.markdown(
                    f"""
<div class="card-box">
  <strong>{html.escape(item.area)}</strong><br/>
  <span style="color:#475569;font-size:0.9rem;">{html.escape(item.context)}</span><br/>
  <span style="color:#1E3A8A;font-size:0.9rem;"><strong>Action:</strong> {html.escape(item.recommendation)}</span>
</div>
                    """,
                    unsafe_allow_html=True,
                )

        st.caption(analysis.limitations_and_disclaimer)

    with tab_skills:
        st.subheader("Categorized Skills Observed in Resume")
        if not analysis.skills:
            st.info("No categorized skills were extracted from the provided text.")
        else:
            for cat in analysis.skills:
                st.markdown(f"**{cat.category}**")
                if cat.skills:
                    badges = "".join(
                        f'<span class="badge badge-blue">{html.escape(skill)}</span>'
                        for skill in cat.skills
                    )
                    st.markdown(badges, unsafe_allow_html=True)
                else:
                    st.caption("None listed.")

        if report.mode == "resume_with_jd":
            st.divider()
            st.subheader("Relevant Keyword Suggestions")
            if analysis.keyword_suggestions:
                badges = "".join(
                    f'<span class="badge badge-amber">{html.escape(kw)}</span>'
                    for kw in analysis.keyword_suggestions
                )
                st.markdown(badges, unsafe_allow_html=True)
                st.caption(
                    "Only include suggested keywords if they accurately reflect your real experience."
                )
            else:
                st.caption("No additional keyword suggestions.")

    with tab_match:
        if report.mode == "resume_only":
            st.info(
                "Job Match is available when you provide a job description. "
                "Paste a target job description above and run the analysis again to compare skills and responsibilities."
            )
        else:
            st.subheader("Key Role Requirements (From Job Description)")
            if analysis.jd_requirements:
                for req in analysis.jd_requirements:
                    st.markdown(f"- {req}")
            else:
                st.caption("No explicit requirements extracted.")

            col_m, col_p, col_g = st.columns(3)
            with col_m:
                st.subheader("Present / Matched")
                if not analysis.matched_skills:
                    st.caption("No matched skills identified.")
                for m in analysis.matched_skills:
                    st.markdown(
                        f'<div class="card-box"><span class="badge badge-green">Present</span>'
                        f"<strong>{html.escape(m.skill)}</strong><br/>"
                        f'<span style="color:#475569;font-size:0.88rem;">{html.escape(m.resume_evidence)}</span></div>',
                        unsafe_allow_html=True,
                    )

            with col_p:
                st.subheader("Partially Evidenced")
                if not analysis.partially_matched_skills:
                    st.caption("No partial matches identified.")
                for pm in analysis.partially_matched_skills:
                    st.markdown(
                        f'<div class="card-box"><span class="badge badge-amber">Partial</span>'
                        f"<strong>{html.escape(pm.skill)}</strong><br/>"
                        f'<span style="color:#475569;font-size:0.88rem;">{html.escape(pm.explanation)}</span></div>',
                        unsafe_allow_html=True,
                    )

            with col_g:
                st.subheader("Missing / Unverified")
                if not analysis.missing_or_unverified_skills:
                    st.caption("No missing skills flagged.")
                for ms in analysis.missing_or_unverified_skills:
                    st.markdown(
                        f'<div class="card-box"><span class="badge badge-slate">Not Found</span>{html.escape(ms)}</div>',
                        unsafe_allow_html=True,
                    )
                st.caption(
                    "Never add a skill you do not genuinely possess; only add missing skills after acquiring them."
                )

            st.divider()
            st.subheader("Responsibility Alignment")
            if not analysis.responsibility_alignment:
                st.caption("No responsibility alignment items returned.")
            for ra in analysis.responsibility_alignment:
                badge_cls = {
                    "strong": "badge-green",
                    "partial": "badge-amber",
                    "not_found": "badge-slate",
                }.get(ra.alignment_level, "badge-slate")
                st.markdown(
                    f'<div class="card-box"><span class="badge {badge_cls}">{html.escape(ra.alignment_level.replace("_", " ").title())}</span>'
                    f"<strong>{html.escape(ra.jd_responsibility)}</strong><br/>"
                    f'<span style="color:#475569;font-size:0.9rem;">{html.escape(ra.evidence_or_gap)}</span></div>',
                    unsafe_allow_html=True,
                )

    with tab_sections:
        st.subheader("Detected Resume Sections")
        if not analysis.detected_sections:
            st.caption("No section breakdown was returned.")
        for sec in analysis.detected_sections:
            badge_cls = {
                "detected": "badge-green",
                "weak_or_unclear": "badge-amber",
                "not_clearly_detected": "badge-slate",
            }.get(sec.status, "badge-slate")
            st.markdown(
                f'<div class="card-box"><span class="badge {badge_cls}">{html.escape(sec.status.replace("_", " ").title())}</span>'
                f"<strong>{html.escape(sec.section_name)}</strong><br/>"
                f'<span style="color:#475569;font-size:0.9rem;">{html.escape(sec.feedback)}</span></div>',
                unsafe_allow_html=True,
            )

        if analysis.formatting_readability_notes:
            st.subheader("Formatting & Readability Notes")
            for note in analysis.formatting_readability_notes:
                st.markdown(f"- {note}")

    with tab_bullets:
        st.subheader("Truthful Bullet Improvements")
        st.caption(
            "Rewrites preserve your original facts and use placeholders where a verified metric is missing."
        )
        if not analysis.bullet_rewrites:
            st.info("No bullet rewrites were generated for this input.")
        for idx, b in enumerate(analysis.bullet_rewrites, start=1):
            with st.container(border=True):
                st.markdown(f"**Bullet {idx}**")
                c1, c2 = st.columns(2)
                with c1:
                    st.markdown("**Original**")
                    st.write(b.original_bullet)
                with c2:
                    st.markdown("**Suggested Revision**")
                    st.write(b.improved_bullet)
                st.caption(f"Factuality note: {b.factuality_note}")


def main() -> None:
    _init_session_state()
    config = load_config()

    with st.sidebar:
        st.title("Settings & Mode")
        st.session_state["demo_mode"] = st.toggle(
            "Demo Mode (Synthetic Data)",
            value=st.session_state["demo_mode"],
            help="Preview the dashboard using synthetic sample data without calling the Gemini API.",
        )
        if st.session_state["demo_mode"]:
            st.session_state["demo_include_jd"] = st.checkbox(
                "Include sample Job Description in Demo",
                value=st.session_state["demo_include_jd"],
            )
            st.warning(DEMO_BANNER)

        st.divider()
        st.session_state["redact_contacts"] = st.checkbox(
            "Redact emails & phone numbers",
            value=st.session_state["redact_contacts"],
            help="Masks common email and phone patterns before sending text to the AI provider. Automated redaction may be incomplete.",
        )
        st.caption(
            "Basic redaction targets common email and phone formats only; review sensitive text before submitting."
        )

        st.divider()
        if config.has_api_key:
            st.success(f"API key detected • Model: `{config.gemini_model}`")
        else:
            st.warning("No GEMINI_API_KEY configured")

        if st.button("Clear / Start Over", use_container_width=True, key="clear_sidebar"):
            _clear_session()
            st.rerun()

    st.title("AI Resume Analyzer")
    st.write(
        "Get grounded, evidence-based resume feedback, optional job-description matching, "
        "and truthful bullet improvements."
    )

    st.markdown(
        '<div class="privacy-box"><strong>Privacy Notice:</strong> When live analysis runs, '
        "extracted resume and job description text is sent to the configured Google Gemini API. "
        "Resumes are kept in your current session only and are never saved to a database or logged.</div>",
        unsafe_allow_html=True,
    )

    if not config.has_api_key and not st.session_state["demo_mode"]:
        _render_setup_screen(config)

    col_left, col_right = st.columns(2)

    uploaded_file = None
    with col_left:
        st.subheader("1. Resume Input")
        input_tab_upload, input_tab_paste = st.tabs(["Upload PDF / DOCX", "Paste Resume Text"])
        with input_tab_upload:
            uploaded_file = st.file_uploader(
                f"Upload a .pdf or .docx file (max {config.max_upload_mb} MB)",
                type=["pdf", "docx"],
                key=f"resume_uploader_{st.session_state['uploader_key']}",
            )
            if uploaded_file is not None:
                st.caption(
                    f"Active upload: `{uploaded_file.name}`. Remove this file to analyze pasted text instead."
                )
        with input_tab_paste:
            st.session_state["pasted_resume"] = st.text_area(
                "Or paste your resume text here",
                value=st.session_state["pasted_resume"],
                height=220,
                placeholder="Paste plain-text resume content...",
                key=f"pasted_resume_input_{st.session_state['uploader_key']}",
            )

    with col_right:
        st.subheader("2. Job Description (Optional)")
        st.session_state["jd_text"] = st.text_area(
            "Paste a target job description for matching & indicative scoring",
            value=st.session_state["jd_text"],
            height=260,
            placeholder="Leave blank for a general resume-only review...",
            key=f"jd_text_input_{st.session_state['uploader_key']}",
        )

    action_col1, action_col2 = st.columns([1.5, 3.5])
    with action_col1:
        if st.session_state["demo_mode"]:
            run_clicked = st.button(
                "Load Demo Analysis",
                type="primary",
                use_container_width=True,
            )
        else:
            run_clicked = st.button(
                "Analyze Resume",
                type="primary",
                use_container_width=True,
                disabled=not config.has_api_key,
            )
    with action_col2:
        if st.session_state["demo_mode"]:
            st.caption(
                "Demo Mode is active. Clicking **Load Demo Analysis** displays synthetic sample output and does not analyze uploaded files."
            )

    if run_clicked:
        st.session_state["last_error"] = None
        if st.session_state["demo_mode"]:
            st.session_state["analysis_report"] = run_demo_analysis(
                include_jd=st.session_state["demo_include_jd"]
            )
        else:
            try:
                with st.spinner("Extracting text and analyzing with Gemini..."):
                    if uploaded_file is not None:
                        doc = extract_uploaded_resume(
                            file_name=uploaded_file.name,
                            file_bytes=uploaded_file.getvalue(),
                            max_upload_bytes=config.max_upload_bytes,
                        )
                    else:
                        doc = extract_pasted_resume(st.session_state["pasted_resume"])

                    report = analyze_resume(
                        document=doc,
                        jd_text=st.session_state["jd_text"],
                        config=config,
                        redact_contacts=st.session_state["redact_contacts"],
                    )
                    st.session_state["analysis_report"] = report
            except (DocumentValidationError, ValueError, LLMProviderError) as exc:
                st.session_state["last_error"] = str(exc)
            except (RuntimeError, OSError, TypeError):
                st.session_state["last_error"] = (
                    "An unexpected error occurred while processing your request. Please try again or click Clear / Start Over."
                )

    if st.session_state["last_error"]:
        st.error(st.session_state["last_error"])

    if st.session_state["analysis_report"] is not None:
        st.divider()
        _render_results(st.session_state["analysis_report"])


if __name__ == "__main__":
    main()
