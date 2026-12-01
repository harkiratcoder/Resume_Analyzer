"""Tests for the FastAPI backend endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import app
from resume_analyzer.demo_data import DEMO_BANNER, build_demo_report

client = TestClient(app)


def test_health_endpoint():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "ok"
    assert "configured" in data
    assert "model" in data
    assert "max_upload_mb" in data
    assert "gemini_api_key" not in data


def test_analyze_demo_mode_endpoint():
    resp = client.post(
        "/api/analyze",
        data={"demo_mode": "true", "demo_include_jd": "true"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["is_demo"] is True
    assert data["demo_banner"] == DEMO_BANNER
    assert data["score"]["available"] is True


def test_analyze_rejects_unsupported_file():
    resp = client.post(
        "/api/analyze",
        files={"file": ("malware.exe", b"binary", "application/octet-stream")},
        data={"demo_mode": "false"},
    )
    # Either 400 from missing key or 400 from unsupported file type; both are safe client errors.
    assert resp.status_code == 400
    assert "detail" in resp.json()


def test_export_pdf_endpoint():
    report = build_demo_report(include_jd=True)
    resp = client.post("/api/export/pdf", json=report.model_dump())
    assert resp.status_code == 200
    assert resp.headers["content-type"] == "application/pdf"
    assert resp.content.startswith(b"%PDF")
