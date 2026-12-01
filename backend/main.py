"""Minimal FastAPI backend exposing the existing resume_analyzer engine."""

from __future__ import annotations

from typing import Annotated

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response

from resume_analyzer.analysis_service import analyze_resume, run_demo_analysis
from resume_analyzer.config import load_config
from resume_analyzer.file_parser import (
    DocumentValidationError,
    extract_pasted_resume,
    extract_uploaded_resume,
)
from resume_analyzer.llm_client import LLMProviderError
from resume_analyzer.report_export import export_report_pdf
from resume_analyzer.schemas import AnalysisReport

app = FastAPI(
    title="AI Resume Analyzer API",
    version="1.0.0",
    description="Grounded resume analysis and optional job-description matching API.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/api/health")
def health_check() -> dict[str, object]:
    """Return service health and non-secret configuration status."""
    config = load_config()
    return {
        "status": "ok",
        "configured": config.has_api_key,
        "model": config.gemini_model,
        "max_upload_mb": config.max_upload_mb,
    }


@app.post("/api/analyze", response_model=AnalysisReport)
async def analyze_endpoint(
    file: Annotated[UploadFile | None, File()] = None,
    resume_text: Annotated[str, Form()] = "",
    jd_text: Annotated[str, Form()] = "",
    redact_contacts: Annotated[bool, Form()] = True,
    demo_mode: Annotated[bool, Form()] = False,
    demo_include_jd: Annotated[bool, Form()] = True,
) -> AnalysisReport:
    """Analyze an uploaded PDF/DOCX or pasted resume text, optionally against a JD."""
    if demo_mode:
        return run_demo_analysis(include_jd=demo_include_jd)

    config = load_config()
    if not config.has_api_key:
        raise HTTPException(
            status_code=400,
            detail="GEMINI_API_KEY is not configured on the backend. Add it to .env or enable Demo Mode.",
        )

    try:
        if file is not None and file.filename:
            file_bytes = await file.read()
            doc = extract_uploaded_resume(
                file_name=file.filename,
                file_bytes=file_bytes,
                max_upload_bytes=config.max_upload_bytes,
            )
        else:
            doc = extract_pasted_resume(resume_text)

        return analyze_resume(
            document=doc,
            jd_text=jd_text,
            config=config,
            redact_contacts=redact_contacts,
        )
    except (DocumentValidationError, ValueError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except LLMProviderError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/api/export/pdf")
def export_pdf_endpoint(report: AnalysisReport) -> Response:
    """Generate and return a downloadable PDF report for the current analysis."""
    pdf_bytes = export_report_pdf(report)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="resume_analysis_report.pdf"'
        },
    )
