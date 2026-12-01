# AI Resume Analyzer

An AI-powered resume feedback and job-description matching application built with **React**, **Vite**, **Tailwind CSS**, **FastAPI**, **PyMuPDF**, **python-docx**, **Pydantic**, **ReportLab**, and the official **Google Gen AI Python SDK (`google-genai`)**.

> **Important:** This tool provides AI-assisted career-coaching guidance. Its compatibility score is an **indicative estimate**, not an official Applicant Tracking System (ATS) score and not a prediction of interview selection.

---

## Features

- **Resume Input:** Upload `.pdf` or `.docx` resumes (up to `MAX_UPLOAD_MB`, default 10 MB) or paste plain-text resumes.
- **Safe Document Extraction:** Extracts PDF text with PyMuPDF (`fitz`) and DOCX text/tables with `python-docx`. Detects empty, corrupt, encrypted, oversized, and likely scanned/image-only PDFs without fabricating text.
- **Two Analysis Modes:**
  - **Resume-Only Review:** Profile summary, detected sections, categorized skills, evidence-backed strengths, improvement areas, readability notes, and truthful bullet rewrites (no JD match score shown).
  - **Resume + Job Description Match:** Role requirements, present/matched skills with resume evidence, partially evidenced skills, missing/unverified skills, responsibility alignment, relevant keyword suggestions, and an **Indicative Resume–JD Match** score.
- **Transparent Indicative Scoring:** Centralized rubric in `resume_analyzer/scoring.py`:
  - Required-skill coverage: **45%**
  - Responsibility alignment: **25%**
  - Role-specific keywords: **15%**
  - Resume structure & readability: **15%**
- **Truthful Bullet Rewrites:** Preserves original facts, tools, and roles; inserts `[add a verified metric, if available]` instead of inventing numbers or outcomes.
- **Privacy & Safety Controls:** Treats resume/JD text as untrusted data (prompt-injection framing), offers optional basic email/phone redaction before calling the AI provider, avoids DB persistence/logging/Streamlit caching of resume text, and includes **Clear / Start Over**.
- **Explicit Demo Mode:** Explore the full UI using synthetic sample data clearly labelled `DEMO DATA — NOT A REAL RESUME ANALYSIS` without an API key.
- **Report Exports:** Download results as **PDF** or **JSON**.

---

## Prerequisites

- **Python 3.11 or 3.12** (tested on Python 3.11.6)
- A **Google Gemini API key** from Google AI Studio (optional if you only want to run **Demo Mode** or the **pytest** suite)

---

## Windows PowerShell Setup

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Upgrade pip and install dependencies
python -m pip install --upgrade pip
pip install -r requirements.txt

# 3. Create your local .env file from the template
Copy-Item .env.example .env
```

Edit `.env` and set your real API key and model:

```dotenv
GEMINI_API_KEY=your_real_gemini_api_key_here
GEMINI_MODEL=gemini-3.5-flash-lite
MAX_UPLOAD_MB=10
REQUEST_TIMEOUT_SECONDS=60
```

> **Note on `GEMINI_MODEL`:** The model identifier is centralized in `resume_analyzer/config.py` and overridden by `GEMINI_MODEL` in `.env` or `.streamlit/secrets.toml`. Older Gemini 2.0/2.5 Flash models have been deprecated/retired; update `GEMINI_MODEL` to any currently supported Gemini Flash model from Google AI Studio if needed.

Alternatively, you can configure secrets in `.streamlit/secrets.toml` (never commit `.env` or `.streamlit/secrets.toml`).

---

## Running the Application (Two Terminals)

**Terminal 1 — FastAPI Backend (`http://localhost:8000`):**

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
```

**Terminal 2 — React + Vite Frontend (`http://localhost:5173`):**

```powershell
cd frontend
npm install
npm run dev
```

*(Optional legacy Streamlit UI: `.\.venv\Scripts\python.exe -m streamlit run app.py`)*

---

## Running Automated Tests

All tests use synthetic fixtures and mocked LLM provider responses — **no live API key is required**:

```powershell
.\.venv\Scripts\Activate.ps1
pytest
```

Optional lint check with Ruff:

```powershell
ruff check .
```

---

## Project Structure

```text
Resume_Analyzer_New/
├── app.py                          # Streamlit UI entry point
├── resume_analyzer/
│   ├── __init__.py
│   ├── config.py                   # Centralized env/secrets configuration
│   ├── file_parser.py              # PDF (PyMuPDF), DOCX (python-docx), & validation
│   ├── text_preprocessor.py        # Normalization, sufficiency checks, basic redaction
│   ├── schemas.py                  # Pydantic v2 structured output & report schemas
│   ├── prompts.py                  # Grounded, injection-safe prompt templates
│   ├── llm_client.py               # Provider interface & Google Gen AI SDK client
│   ├── scoring.py                  # Documented 45/25/15/15 indicative scoring rubric
│   ├── demo_data.py                # Synthetic demo output (explicitly labelled)
│   ├── analysis_service.py         # End-to-end orchestration service
│   └── report_export.py            # PDF (ReportLab) and JSON export
├── tests/
│   ├── test_file_parser.py
│   ├── test_validation.py
│   ├── test_scoring.py
│   ├── test_schemas.py
│   ├── test_redaction.py
│   ├── test_analysis_service.py
│   └── test_report_export.py
├── sample_data/
│   └── README.md
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Privacy & Known Limitations

- **Provider data transmission:** Live analysis sends extracted resume and job description text to the configured Google Gemini API, subject to Google's API data handling terms.
- **Incomplete automated redaction:** The optional redaction toggle masks common email and phone patterns only; names, addresses, URLs, or unusual phone formats may remain.
- **No OCR:** Scanned or image-only PDFs cannot be read in this MVP; export a text-based PDF/DOCX or paste text directly.
- **Layout loss:** Text extraction from multi-column or heavily styled PDFs can lose visual hierarchy.
- **Indicative score only:** The compatibility score is a transparent, model-assisted estimate and does not replicate any commercial ATS.
- **AI verification required:** Always review every suggestion and verify any `[add a verified metric, if available]` placeholders before updating your resume.
