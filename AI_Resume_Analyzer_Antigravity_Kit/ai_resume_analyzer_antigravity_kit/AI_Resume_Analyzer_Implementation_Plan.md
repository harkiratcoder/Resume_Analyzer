# AI Resume Analyzer — Implementation Plan

**Project:** AI Resume Analyzer  
**Version:** 1.0  
**Build environment:** Google Antigravity  
**Approach:** Two main Antigravity prompts — Plan + Build, then QA + Polish

---

## 1. Product direction

Build a polished, single-user, local-first resume feedback application. The MVP uses Streamlit for the interface and Python services for document processing, scoring, LLM orchestration, validation, and exports. Gemini is the initial LLM provider, isolated behind a client module so that another provider can be added later without rewriting the application.

No database is needed for the MVP. Resumes and job descriptions remain in the current session only and are not intentionally persisted.

## 2. Build principles

1. **Ground every finding:** Show evidence from the resume or JD where possible.
2. **No fabricated achievements:** Never invent metrics, responsibilities, tools, or qualifications.
3. **Transparent scoring:** Label the score as an indicative resume–JD match estimate, not an official ATS score.
4. **Privacy by default:** No database, no resume-content logs, no content caching, and a clear session reset.
5. **Small, testable modules:** Keep UI, extraction, prompts, LLM calls, scoring, validation, and exports separate.
6. **Demo without API credentials:** Use synthetic, clearly labelled demo output.
7. **Build and verify:** Run tests and launch the application; do not stop at generating code.

## 3. Architecture

```text
User
  |
  v
Streamlit UI (app.py)
  |
  v
Input validation and session handling
  |
  v
Document extraction and text normalization
  |                         |
  |                         +--> Optional contact-detail redaction
  v
Analysis service
  |
  +--> Prompt templates
  |
  +--> Gemini provider client
  |
  +--> Pydantic response validation
  |
  v
Scoring and evidence checks
  |
  v
Results dashboard
  |
  +--> PDF export
  +--> JSON export
  +--> Clear session
```

## 4. Delivery phases

### Phase 0 — Workspace inspection and implementation plan

- Inspect the existing workspace before creating or overwriting files.
- Identify whether the folder already contains a project.
- Read `AI_Resume_Analyzer_Requirements.md` and this plan.
- Resolve the actual current Gemini SDK/model configuration using current official documentation if internet access is available.
- Produce a task checklist and architecture summary.
- Preserve useful existing files; do not overwrite user work without inspection.

**Exit condition:** A reviewed implementation plan and an agreed file layout exist before coding begins.

### Phase 1 — Foundation and configuration

- Create the project structure.
- Create `requirements.txt`, `.env.example`, `.gitignore`, and README skeleton.
- Implement centralized configuration and safe secret loading.
- Implement Pydantic response models.
- Set Python compatibility target to 3.11 or 3.12.

**Exit condition:** Imports and basic application startup work without requiring a live API key.

### Phase 2 — Document intake and preprocessing

- Implement PDF extraction with PyMuPDF.
- Implement DOCX extraction with python-docx.
- Support pasted resume text.
- Validate extension, file size, empty/corrupt/encrypted documents, and minimum useful text.
- Detect likely scanned PDFs and explain the OCR limitation.
- Normalize whitespace while preserving headings/bullets where possible.
- Implement optional email/phone redaction.

**Exit condition:** Unit tests cover successful and failed document extraction and validation.

### Phase 3 — LLM analysis service

- Create provider abstraction and Gemini implementation.
- Keep model name configurable through `GEMINI_MODEL`.
- Create explicit prompt templates for resume-only review and resume-plus-JD comparison.
- Treat all uploaded/pasted content as untrusted data and ignore instructions embedded in it.
- Request structured output and validate it with Pydantic.
- Add timeouts, bounded retry/error handling, and safe user-facing errors.
- Add a synthetic demo mode that is explicitly labelled.

**Exit condition:** Mocked tests verify analysis flow and invalid model responses; live API test is optional and only runs when a key is configured.

### Phase 4 — Scoring and recommendations

- Implement a single documented scoring module.
- Use the rubric in the requirements: skill coverage 45%, responsibilities 25%, role keywords 15%, structure/readability 15%.
- Keep score components visible and explain their meaning.
- Do not show a JD score without a JD or when the input is insufficient.
- Validate bullet rewrites against source facts and flag any unsupported metrics or claims.

**Exit condition:** Scoring tests cover boundary cases, missing data, and score-component consistency.

### Phase 5 — UI and report exports

- Build an uncluttered, responsive Streamlit interface.
- Include upload/paste inputs, JD text area, privacy notice, optional redaction, analysis progress, and clear errors.
- Create results views for overview, skills, JD matching, section feedback, and bullet improvements.
- Add PDF and JSON downloads.
- Add Clear / Start Over.

**Exit condition:** Complete user journey works in the local app, including demo mode.

### Phase 6 — QA, documentation, and release readiness

- Run formatting/lint checks and the full test suite.
- Run the app and inspect the interface using Antigravity's browser capability if available; otherwise use local smoke tests and document the limitation.
- Fix runtime, UI, validation, and export errors.
- Verify no secrets or resume text are committed/logged.
- Complete README and known-limitations section.
- Provide an honest final implementation summary and list any remaining issues.

**Exit condition:** Acceptance criteria in `AI_Resume_Analyzer_Requirements.md` are met or any unmet criteria are explicitly listed.

## 5. Two-prompt execution strategy

### Prompt 1 — Plan and build

Use the first prompt from `AI_Resume_Analyzer_Antigravity_Prompts.md`. It asks Antigravity to inspect the workspace, present the execution plan before edits, then implement the complete MVP from the requirements. It covers Phases 0–5.

### Prompt 2 — Independent QA and polish

After Prompt 1 finishes, use the second prompt. It asks Antigravity to audit the whole project, run tests, launch and inspect the app, fix issues, and verify acceptance criteria. It covers Phase 6 and any defects discovered.

Do not split each feature into separate prompts unless Antigravity reaches a genuine blocker or the model context becomes insufficient.

## 6. Suggested commands

Windows PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

macOS/Linux:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
streamlit run app.py
```

Add the real API key only to the local `.env` file or Streamlit secrets. Never paste a real key into a source file or commit it to Git.

## 7. Definition of done

- The app starts from a clean environment using README instructions.
- Resume upload and pasted text work.
- PDF/DOCX parsing handles expected failure cases.
- Resume-only review and JD comparison are distinct modes.
- AI output is structured, schema-validated, evidence-based, and clearly caveated.
- The score is transparent and not represented as a real ATS vendor score.
- Bullet suggestions do not create facts.
- Demo mode is labelled synthetic.
- PDF and JSON report downloads work.
- Clear / Start Over removes current analysis data.
- Automated tests pass without a live API key.
- README covers setup, run, tests, privacy, configuration, and limitations.
- Final agent response lists changed files, commands run, test results, and any unresolved problems.

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| PDF text extraction is incomplete | Detect low/empty extraction and explain limitation; no fake OCR |
| LLM invents experience | Require source evidence, validate output, use factuality notes and user review |
| API/model changes | Isolate provider; configure model through environment variable |
| API key unavailable | Explicit demo mode and clear setup instructions |
| Sensitive resume text leaks into logs | No content logging, no DB, no content caching, clear session action |
| Misleading ATS score | Use “indicative match” wording and publish rubric/limitations |
| Agent overbuilds | Enforce MVP non-goals and require approval before adding database/authentication/deployment integrations |

## 9. Scope control

Do not add authentication, SQL database, user history, paid billing, job scraping, candidate ranking, OCR, or multi-agent orchestration during the MVP unless the project owner explicitly changes the requirements. Prioritize a complete, tested, explainable core application over a larger unfinished feature set.
