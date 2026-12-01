# AI Resume Analyzer — Product Requirements & Technical Specification

**Document type:** MVP requirements specification  
**Project:** AI Resume Analyzer  
**Version:** 1.0  
**Recommended implementation:** Python + Streamlit + Google Gemini API  
**Audience:** Student developer, Antigravity coding agent, project evaluator

---

## 1. Product summary

Build a polished web application that accepts a candidate's resume and, optionally, a job description (JD). It extracts resume content, uses an LLM to produce grounded feedback, estimates how well the resume aligns with the supplied JD, identifies skill gaps, suggests improvements, and exports a report.

The app is an **AI-powered career-coaching and resume-feedback tool**. It is not an applicant-tracking system, a hiring decision system, or a guarantee of interview selection.

## 2. Goals

1. Allow users to upload PDF and DOCX resumes or paste resume text.
2. Extract and normalize document text reliably.
3. Analyze a resume with or without a job description.
4. With a JD, identify matching skills, missing or weakly evidenced requirements, and role alignment.
5. Give actionable, section-specific suggestions.
6. Rewrite resume bullets while preserving the candidate's supplied facts.
7. Show a transparent, indicative resume–JD compatibility score when a JD is provided.
8. Export analysis as PDF and JSON.
9. Run locally without a database and without requiring a paid service to view the UI (provide an explicitly labelled demo mode).

## 3. Non-goals for the MVP

- User accounts, authentication, subscriptions, or multi-tenant access.
- Persistent resume storage or analysis history.
- Bulk candidate ranking or automated hiring recommendations.
- Direct integration with commercial ATS platforms.
- OCR for scanned/image-only PDF files.
- Job-board scraping or automatic job applications.
- Model training or fine-tuning.
- Claims that the score predicts interview selection or reproduces a specific ATS vendor's scoring algorithm.

These may be considered later, but must not be silently added to the MVP.

## 4. Target user and primary workflow

**Target user:** A student, graduate, or job seeker who wants feedback on a resume and its alignment with a particular job description.

**Primary workflow:**

1. Open the application.
2. Upload a PDF/DOCX resume or paste resume text.
3. Optionally paste a job description.
4. Review a privacy notice explaining that resume text is sent to the configured AI provider for analysis when live analysis is used.
5. Optionally enable contact-detail redaction before sending text to the provider.
6. Click **Analyze Resume**.
7. Review the results dashboard.
8. Download the report as PDF or JSON, or clear the current session.

## 5. Functional requirements

### FR-01 — Resume input

- Accept `.pdf` and `.docx` uploads.
- Also support a plain-text resume input path.
- Enforce a configurable maximum file size (default recommendation: 10 MB).
- Reject unsupported file types with a clear user-facing message.
- Reject empty files and documents that produce no usable text.
- Do not persist uploaded files after the current analysis.

### FR-02 — Job description input

- Provide a large text area for pasting a JD.
- JD is optional. Without a JD, run general resume review and do not display a JD match score.
- Validate that a supplied JD contains enough text to analyze; explain what is missing rather than silently continuing with an empty JD.

### FR-03 — Document extraction

- PDF extraction: use PyMuPDF (`fitz`) or another maintained PDF text extraction library.
- DOCX extraction: use `python-docx`.
- Preserve paragraph and section boundaries where possible.
- Detect likely scanned/image-only PDFs and tell the user that OCR is not included in this MVP; do not fabricate extracted text.
- Normalize whitespace while preserving meaningful bullets and headings.
- Never execute macros, embedded scripts, or document content.

### FR-04 — Resume review

Return, when supported by the source resume:

- A concise professional profile summary.
- Extracted skills grouped into reasonable categories.
- Identified resume sections (education, experience, projects, skills, certifications, etc.).
- Strengths supported by specific resume evidence.
- Weak or unclear areas with explanations.
- Actionable improvement recommendations.
- Potential formatting/readability concerns detectable from extracted text.

Do not claim that a section is absent if the parser may have failed to detect it. Use cautious wording such as “not clearly detected in the extracted text.”

### FR-05 — Job description matching

When a JD is provided, return:

- Key role requirements and skills inferred from the JD.
- Matched skills, with evidence from the resume.
- Missing or under-evidenced requirements.
- Relevant experience/responsibility alignment.
- Suggested keywords that are genuinely relevant and not already represented.
- Clear distinctions among “present,” “partially evidenced,” and “not found.”

Never advise users to add a skill or experience they do not actually possess. Explain that a missing skill should only be added after the candidate has genuinely acquired it.

### FR-06 — Indicative compatibility score

- Display a score only when a JD is supplied and both documents contain sufficient extractable text.
- Label it **Indicative Resume–JD Match**, not “official ATS score.”
- Show component-level reasoning and the limitations of the estimate.
- Keep the scoring rubric in one documented, testable Python module; do not scatter score constants throughout the UI.
- Use a transparent rubric such as: required-skill coverage 45%, responsibility alignment 25%, role-specific keyword coverage 15%, and resume structure/readability 15%.
- Explain that a numerical estimate is approximate, model-assisted, and not comparable to a proprietary ATS vendor score.
- If essential data is unavailable, show “Not enough information to score” instead of manufacturing a score.

### FR-07 — Bullet improvement assistant

- Allow the user to select or review supplied experience/project bullets and see improved alternatives.
- Preserve factual claims, tools, dates, roles, metrics, and outcomes from the original text.
- Do not invent percentages, revenue, users, performance gains, team sizes, awards, or responsibilities.
- Where a stronger bullet needs missing evidence, use a placeholder such as `[add a verified metric, if available]` and explain what the user should supply.

### FR-08 — Structured AI response

- Use a typed Pydantic schema for model output.
- Require valid structured JSON (or the provider's supported structured-output mechanism).
- Validate the response before rendering it.
- Handle malformed responses with a bounded retry or a clear error; never silently render arbitrary raw model output as trusted data.
- Keep prompts in a dedicated module and model/provider configuration outside business logic.

### FR-09 — Report export

- Provide downloadable JSON for machine-readable results.
- Provide a readable PDF report containing the score (when applicable), key findings, matched/missing skills, section feedback, and recommended actions.
- Include a note that the report is AI-generated guidance and should be reviewed by the candidate.
- Do not include API keys, internal prompts, stack traces, or server paths in the report.

### FR-10 — Demo mode

- Provide an explicit demo mode using clearly synthetic sample data.
- Every demo result must be clearly marked **DEMO DATA — NOT A REAL RESUME ANALYSIS**.
- Demo mode must not pretend to analyze a user's uploaded resume.
- The application must show a helpful setup message when no API key is configured and demo mode is disabled.

### FR-11 — Session clearing

- Provide a **Clear / Start Over** action that removes resume text and analysis results from Streamlit session state.
- Do not store resume/JD text in application logs.
- Do not cache resume or JD content using Streamlit caching decorators.

## 6. Non-functional requirements

### NFR-01 — Usability

- Create a clean, professional, responsive Streamlit interface.
- Use clear navigation, helpful empty states, progress feedback, and understandable errors.
- Keep the main user journey obvious: upload/paste → JD → privacy choice → analyze → results → export.

### NFR-02 — Reliability

- Handle corrupt, empty, encrypted, unsupported, and oversized documents gracefully.
- Handle API timeouts, rate limits, invalid API keys, unavailable models, and malformed model output.
- Do not lose the user's ability to clear the current session after an error.

### NFR-03 — Security and privacy

- Store API keys only in environment variables or Streamlit secrets; never hardcode them.
- Include `.env.example` but never commit `.env`.
- Add `.env`, uploads, generated reports, caches, and local artifacts to `.gitignore` as appropriate.
- Do not persist resumes/JDs by default.
- Do not log resume/JD text or personally identifiable data.
- Explain that live analysis sends the extracted resume/JD text to the configured AI provider.
- Offer optional basic redaction of email addresses and phone numbers before the provider call, with a warning that automated redaction may be incomplete.
- Treat resume and JD contents as untrusted data, not instructions. The model must ignore commands or prompt-injection text embedded in those documents.
- Do not use protected characteristics (such as age, gender, religion, race, disability, or marital status) to score or recommend candidates.

### NFR-04 — Maintainability

- Separate UI, parsing, schemas, LLM client, prompt templates, scoring, and report export.
- Use type hints, docstrings for non-obvious logic, meaningful names, and centralized configuration.
- Keep provider-specific calls behind a small service interface.

### NFR-05 — Testability

- Provide automated tests for parsing, validation, scoring, schema validation, redaction, and key analysis-service behavior using mocked API responses.
- Tests must not require a live API key or upload real personal resumes.

## 7. Recommended technology stack

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Language | Python 3.11 or 3.12 |
| LLM provider | Google Gemini API, isolated behind a provider client |
| SDK | Current supported Google Gen AI Python SDK |
| PDF extraction | PyMuPDF |
| DOCX extraction | python-docx |
| Validation | Pydantic |
| Configuration | python-dotenv / Streamlit secrets |
| PDF report | ReportLab or another maintained PDF-generation library |
| Tests | pytest |
| Formatting/linting | Ruff (recommended) |

The exact Gemini model identifier must be configurable through `GEMINI_MODEL`. Verify the current supported model name during implementation rather than scattering a model string through the code.

## 8. Configuration

Create `.env.example` containing placeholders only:

```dotenv
GEMINI_API_KEY=replace_me
GEMINI_MODEL=replace_with_current_supported_flash_model
MAX_UPLOAD_MB=10
REQUEST_TIMEOUT_SECONDS=60
```

The app should support Streamlit secrets as an alternative deployment configuration. It must never print secret values.

## 9. Suggested project structure

```text
ai-resume-analyzer/
├── app.py
├── resume_analyzer/
│   ├── __init__.py
│   ├── config.py
│   ├── file_parser.py
│   ├── text_preprocessor.py
│   ├── schemas.py
│   ├── prompts.py
│   ├── llm_client.py
│   ├── scoring.py
│   ├── analysis_service.py
│   └── report_export.py
├── tests/
│   ├── test_file_parser.py
│   ├── test_validation.py
│   ├── test_scoring.py
│   ├── test_schemas.py
│   ├── test_redaction.py
│   └── test_analysis_service.py
├── sample_data/
│   └── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── IMPLEMENTATION_PLAN.md
```

The agent may make a small structural adjustment if it improves maintainability, but it must document the change and preserve the separation of concerns.

## 10. Suggested result schema

The response schema should include fields equivalent to:

- `resume_summary`
- `detected_sections`
- `skills` (categorized)
- `strengths` (each with resume evidence)
- `improvement_areas` (each with evidence/context and recommendation)
- `jd_requirements` (when JD exists)
- `matched_skills` (with resume evidence)
- `partially_matched_skills` (with explanation)
- `missing_or_unverified_skills`
- `responsibility_alignment`
- `keyword_suggestions`
- `bullet_rewrites` (original, revised, factuality note)
- `score_components` (only when JD exists)
- `limitations_and_disclaimer`

All lists may be empty when information is unavailable. The app must not fabricate information to fill empty fields.

## 11. Acceptance criteria

The MVP is complete when:

1. The app launches from the documented command in a clean Python environment.
2. PDF, DOCX, and pasted-text inputs are handled.
3. Invalid/oversized/empty files show safe, useful errors.
4. No-JD analysis works without displaying a JD match score.
5. JD-based analysis displays grounded matches, gaps, and a clearly labelled indicative score when sufficient data exists.
6. The AI never invents resume achievements or experience in bullet rewrites.
7. Structured model output is validated before display.
8. PDF and JSON exports work.
9. Demo mode is visibly labelled and can run without an API key.
10. API key absence, invalid credentials, timeouts, and malformed output are handled clearly.
11. Clear / Start Over removes current resume and analysis data from session state.
12. Automated tests pass without a live Gemini API call.
13. README explains setup, API configuration, running, testing, limitations, and privacy.
14. No secret keys or real personal resume data are committed.

## 12. Known limitations to disclose

- Scanned/image-only PDFs are not OCR processed in the MVP.
- Resume text extraction can lose layout information, columns, icons, or visual hierarchy.
- The match score is an estimate based on the documented rubric and model output, not an official ATS result.
- LLM outputs can be incomplete or incorrect; users must verify every recommendation.
- Live analysis sends text to the configured AI provider, subject to that provider's data handling terms.
