"""Tests for JSON and PDF report exports."""

from __future__ import annotations

import json

from resume_analyzer.demo_data import DEMO_BANNER, build_demo_report
from resume_analyzer.report_export import export_report_json, export_report_pdf


def test_json_export_is_valid_and_strips_server_paths():
    report = build_demo_report(include_jd=True).model_copy(
        update={"file_name": r"C:\Users\example\Desktop\secret_resume.pdf"}
    )
    raw_json = export_report_json(report)
    parsed = json.loads(raw_json)
    assert parsed["is_demo"] is True
    assert parsed["demo_banner"] == DEMO_BANNER
    assert parsed["file_name"] == "secret_resume.pdf"
    assert "C:\\Users" not in raw_json


def test_pdf_export_generates_non_empty_pdf():
    report = build_demo_report(include_jd=True)
    pdf_bytes = export_report_pdf(report)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000


def test_pdf_export_handles_unicode_and_xml_characters():
    report = build_demo_report(include_jd=False)
    updated_analysis = report.analysis.model_copy(
        update={
            "resume_summary": "Built C++ <iostream> & Java List<String> — 100% tested • 'clean' “code”."
        }
    )
    pdf_bytes = export_report_pdf(report.model_copy(update={"analysis": updated_analysis}))
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 1000
