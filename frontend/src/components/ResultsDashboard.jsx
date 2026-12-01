import { useState } from 'react';
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  FileJson,
  FileText,
  Lightbulb,
  RotateCcw,
  ShieldAlert,
  Sparkles,
  Target,
} from 'lucide-react';
import { exportJsonReport, exportPdfReport } from '../services/api';

const TABS = [
  { id: 'overview', label: 'Overview' },
  { id: 'skills', label: 'Skills & Keywords' },
  { id: 'match', label: 'Job Match' },
  { id: 'sections', label: 'Sections & Feedback' },
  { id: 'bullets', label: 'Bullet Improvements' },
];

export default function ResultsDashboard({ report, onClear }) {
  const [activeTab, setActiveTab] = useState('overview');
  const [pdfLoading, setPdfLoading] = useState(false);
  const [exportError, setExportError] = useState('');

  const { analysis, score } = report;

  const handleDownloadPdf = async () => {
    setExportError('');
    setPdfLoading(true);
    try {
      await exportPdfReport(report);
    } catch (err) {
      setExportError(err.message || 'Unable to download PDF report.');
    } finally {
      setPdfLoading(false);
    }
  };

  return (
    <section className="space-y-6">
      {report.is_demo && (
        <div className="flex items-start gap-3 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3.5 text-sm text-rose-900 shadow-2xs">
          <AlertTriangle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
          <div>
            <p className="font-semibold">
              {report.demo_banner || 'DEMO DATA — NOT A REAL RESUME ANALYSIS'}
            </p>
            <p className="mt-0.5 text-rose-700">
              Synthetic sample output for previewing the interface. Uploaded or pasted resumes are not analyzed in Demo Mode.
            </p>
          </div>
        </div>
      )}

      {report.extraction_warnings?.map((warning, idx) => (
        <div
          key={idx}
          className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900"
        >
          <AlertTriangle className="mt-0.5 h-4 w-4 shrink-0 text-amber-600" />
          <span>{warning}</span>
        </div>
      ))}

      {report.redaction_summary && (
        <div className="flex items-start gap-3 rounded-2xl border border-cyan-200 bg-cyan-50/70 px-4 py-3 text-sm text-cyan-950">
          <ShieldAlert className="mt-0.5 h-4 w-4 shrink-0 text-cyan-700" />
          <span>{report.redaction_summary}</span>
        </div>
      )}

      {/* Action / Export Bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-indigo-100 bg-white p-4 shadow-xs">
        <div className="flex flex-wrap items-center gap-2 text-xs text-slate-600">
          <span className="rounded-full bg-indigo-50 px-3 py-1 font-semibold text-indigo-700">
            {report.mode === 'resume_with_jd' ? 'Resume + Job Description' : 'Resume-Only Review'}
          </span>
          <span className="rounded-full bg-slate-100 px-3 py-1 font-medium text-slate-700">
            Source: {report.source_type?.toUpperCase()}
          </span>
          {report.file_name && (
            <span className="truncate rounded-full bg-slate-100 px-3 py-1 font-medium text-slate-700">
              {report.file_name}
            </span>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2.5">
          <button
            type="button"
            onClick={handleDownloadPdf}
            disabled={pdfLoading}
            className="inline-flex items-center gap-2 rounded-xl border border-indigo-200 bg-indigo-50 px-3.5 py-2 text-sm font-medium text-indigo-700 transition hover:bg-indigo-100 disabled:opacity-60"
          >
            <Download className="h-4 w-4" />
            {pdfLoading ? 'Generating PDF...' : 'Download PDF'}
          </button>
          <button
            type="button"
            onClick={() => exportJsonReport(report)}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium text-slate-700 transition hover:bg-slate-50"
          >
            <FileJson className="h-4 w-4" />
            Download JSON
          </button>
          <button
            type="button"
            onClick={onClear}
            className="inline-flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-3.5 py-2 text-sm font-medium text-slate-600 transition hover:bg-rose-50 hover:text-rose-700"
          >
            <RotateCcw className="h-4 w-4" />
            Clear / Start Over
          </button>
        </div>
      </div>

      {exportError && (
        <div className="rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm text-rose-800">
          {exportError}
        </div>
      )}

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-slate-200 pb-2">
        {TABS.map((tab) => {
          const isActive = activeTab === tab.id;
          return (
            <button
              key={tab.id}
              type="button"
              onClick={() => setActiveTab(tab.id)}
              className={`rounded-xl px-4 py-2 text-sm font-medium transition ${
                isActive
                  ? 'bg-indigo-600 text-white shadow-xs'
                  : 'text-slate-600 hover:bg-white hover:text-slate-900'
              }`}
            >
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* Tab Content */}
      {activeTab === 'overview' && (
        <div className="space-y-6">
          {report.mode === 'resume_with_jd' && (
            <div className="rounded-2xl border border-indigo-100 bg-gradient-to-br from-white via-violet-50/40 to-cyan-50/50 p-6 shadow-xs">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-xs font-semibold tracking-wider text-indigo-600 uppercase">
                    Indicative Resume–JD Match
                  </p>
                  <h3 className="mt-1 text-3xl font-bold text-slate-900">
                    {score.available && score.overall_score !== null
                      ? `${score.overall_score.toFixed(1)} / 100`
                      : score.status_label}
                  </h3>
                </div>
                {score.available && score.overall_score !== null && (
                  <div className="w-full max-w-xs">
                    <div className="h-2.5 w-full overflow-hidden rounded-full bg-slate-200">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-indigo-600 to-cyan-500"
                        style={{ width: `${Math.min(100, Math.max(0, score.overall_score))}%` }}
                      />
                    </div>
                  </div>
                )}
              </div>

              {score.available && (
                <div className="mt-5 grid grid-cols-2 gap-3 sm:grid-cols-4">
                  <div className="rounded-xl border border-white bg-white/80 p-3">
                    <p className="text-xs text-slate-500">Required Skills (45%)</p>
                    <p className="mt-1 text-lg font-semibold text-slate-900">
                      {score.required_skill_coverage?.toFixed(0)}
                    </p>
                  </div>
                  <div className="rounded-xl border border-white bg-white/80 p-3">
                    <p className="text-xs text-slate-500">Responsibilities (25%)</p>
                    <p className="mt-1 text-lg font-semibold text-slate-900">
                      {score.responsibility_alignment?.toFixed(0)}
                    </p>
                  </div>
                  <div className="rounded-xl border border-white bg-white/80 p-3">
                    <p className="text-xs text-slate-500">Role Keywords (15%)</p>
                    <p className="mt-1 text-lg font-semibold text-slate-900">
                      {score.role_specific_keywords?.toFixed(0)}
                    </p>
                  </div>
                  <div className="rounded-xl border border-white bg-white/80 p-3">
                    <p className="text-xs text-slate-500">Readability (15%)</p>
                    <p className="mt-1 text-lg font-semibold text-slate-900">
                      {score.resume_structure_readability?.toFixed(0)}
                    </p>
                  </div>
                </div>
              )}

              {score.reasoning && (
                <p className="mt-4 text-sm text-slate-700">{score.reasoning}</p>
              )}
              <p className="mt-2 text-xs text-slate-500">{score.disclaimer}</p>
            </div>
          )}

          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2 text-slate-900">
              <FileText className="h-5 w-5 text-indigo-600" />
              <h3 className="text-lg font-semibold">Resume Overview</h3>
            </div>
            <p className="mt-3 text-sm leading-relaxed text-slate-700">
              {analysis.resume_summary}
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2">
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex items-center gap-2 text-emerald-700">
                <CheckCircle2 className="h-5 w-5" />
                <h3 className="text-base font-semibold text-slate-900">
                  Strengths (Evidence-Based)
                </h3>
              </div>
              <div className="mt-4 space-y-3">
                {analysis.strengths?.length ? (
                  analysis.strengths.map((item, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-emerald-100 bg-emerald-50/40 p-3.5"
                    >
                      <p className="text-sm font-semibold text-slate-900">{item.point}</p>
                      <p className="mt-1 text-xs text-slate-600">
                        <span className="font-medium text-slate-700">Evidence:</span> {item.evidence}
                      </p>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-slate-500">No specific strengths were extracted.</p>
                )}
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <div className="flex items-center gap-2 text-amber-600">
                <Lightbulb className="h-5 w-5" />
                <h3 className="text-base font-semibold text-slate-900">
                  Weaknesses & Actionable Recommendations
                </h3>
              </div>
              <div className="mt-4 space-y-3">
                {analysis.improvement_areas?.length ? (
                  analysis.improvement_areas.map((item, idx) => (
                    <div
                      key={idx}
                      className="rounded-xl border border-amber-100 bg-amber-50/40 p-3.5"
                    >
                      <p className="text-sm font-semibold text-slate-900">{item.area}</p>
                      <p className="mt-1 text-xs text-slate-600">{item.context}</p>
                      <p className="mt-1.5 text-xs font-medium text-indigo-800">
                        Action: {item.recommendation}
                      </p>
                    </div>
                  ))
                ) : (
                  <p className="text-sm text-slate-500">No improvement areas reported.</p>
                )}
              </div>
            </div>
          </div>

          <p className="text-xs text-slate-500">{analysis.limitations_and_disclaimer}</p>
        </div>
      )}

      {activeTab === 'skills' && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <h3 className="text-lg font-semibold text-slate-900">
              Categorized Technical & Soft Skills
            </h3>
            {analysis.skills?.length ? (
              <div className="mt-4 grid gap-4 sm:grid-cols-2">
                {analysis.skills.map((cat, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-slate-50/70 p-4"
                  >
                    <p className="text-sm font-semibold text-slate-800">{cat.category}</p>
                    <div className="mt-2.5 flex flex-wrap gap-1.5">
                      {cat.skills?.length ? (
                        cat.skills.map((skill, sIdx) => (
                          <span
                            key={sIdx}
                            className="rounded-full border border-indigo-200 bg-indigo-50 px-2.5 py-0.5 text-xs font-medium text-indigo-700"
                          >
                            {skill}
                          </span>
                        ))
                      ) : (
                        <span className="text-xs text-slate-500">None listed</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="mt-3 text-sm text-slate-500">
                No categorized skills were extracted from the provided text.
              </p>
            )}
          </div>

          {report.mode === 'resume_with_jd' && (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <h3 className="text-base font-semibold text-slate-900">
                Relevant Keyword Suggestions
              </h3>
              <p className="mt-1 text-xs text-slate-500">
                Only include suggested keywords if they accurately reflect your real experience.
              </p>
              <div className="mt-3 flex flex-wrap gap-2">
                {analysis.keyword_suggestions?.length ? (
                  analysis.keyword_suggestions.map((kw, idx) => (
                    <span
                      key={idx}
                      className="rounded-full border border-amber-200 bg-amber-50 px-3 py-1 text-xs font-medium text-amber-800"
                    >
                      {kw}
                    </span>
                  ))
                ) : (
                  <span className="text-sm text-slate-500">No additional keyword suggestions.</span>
                )}
              </div>
            </div>
          )}
        </div>
      )}

      {activeTab === 'match' && (
        <div className="space-y-6">
          {report.mode === 'resume_only' ? (
            <div className="rounded-2xl border border-indigo-100 bg-indigo-50/50 p-6 text-sm text-indigo-900">
              Job Match details are shown when an optional Job Description is provided. Paste a target job description above and run the analysis again to compare skills and responsibilities.
            </div>
          ) : (
            <>
              <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                <div className="flex items-center gap-2">
                  <Target className="h-5 w-5 text-indigo-600" />
                  <h3 className="text-base font-semibold text-slate-900">
                    Key Role Requirements (From Job Description)
                  </h3>
                </div>
                <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-slate-700">
                  {analysis.jd_requirements?.length ? (
                    analysis.jd_requirements.map((req, idx) => <li key={idx}>{req}</li>)
                  ) : (
                    <li className="list-none pl-0 text-slate-500">No explicit requirements extracted.</li>
                  )}
                </ul>
              </div>

              <div className="grid gap-4 lg:grid-cols-3">
                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <h4 className="text-sm font-semibold text-emerald-700">Present / Matched</h4>
                  <div className="mt-3 space-y-2.5">
                    {analysis.matched_skills?.length ? (
                      analysis.matched_skills.map((m, idx) => (
                        <div key={idx} className="rounded-xl bg-emerald-50/60 p-3 text-xs">
                          <p className="font-semibold text-slate-900">{m.skill}</p>
                          <p className="mt-1 text-slate-600">{m.resume_evidence}</p>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">No matched skills identified.</p>
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <h4 className="text-sm font-semibold text-amber-700">Partially Evidenced</h4>
                  <div className="mt-3 space-y-2.5">
                    {analysis.partially_matched_skills?.length ? (
                      analysis.partially_matched_skills.map((pm, idx) => (
                        <div key={idx} className="rounded-xl bg-amber-50/60 p-3 text-xs">
                          <p className="font-semibold text-slate-900">{pm.skill}</p>
                          <p className="mt-1 text-slate-600">{pm.explanation}</p>
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">No partial matches identified.</p>
                    )}
                  </div>
                </div>

                <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
                  <h4 className="text-sm font-semibold text-slate-700">Missing / Unverified</h4>
                  <div className="mt-3 space-y-2">
                    {analysis.missing_or_unverified_skills?.length ? (
                      analysis.missing_or_unverified_skills.map((ms, idx) => (
                        <div key={idx} className="rounded-xl bg-slate-100 p-3 text-xs text-slate-800">
                          {ms}
                        </div>
                      ))
                    ) : (
                      <p className="text-xs text-slate-500">No missing skills flagged.</p>
                    )}
                  </div>
                  <p className="mt-3 text-[11px] text-slate-500">
                    Never add a skill you do not genuinely possess; only add missing skills after acquiring them.
                  </p>
                </div>
              </div>

              <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
                <h3 className="text-base font-semibold text-slate-900">Responsibility Alignment</h3>
                <div className="mt-3 space-y-3">
                  {analysis.responsibility_alignment?.length ? (
                    analysis.responsibility_alignment.map((ra, idx) => (
                      <div
                        key={idx}
                        className="rounded-xl border border-slate-100 bg-slate-50/70 p-3.5"
                      >
                        <div className="flex flex-wrap items-center justify-between gap-2">
                          <p className="text-sm font-semibold text-slate-900">
                            {ra.jd_responsibility}
                          </p>
                          <span
                            className={`rounded-full px-2.5 py-0.5 text-xs font-medium capitalize ${
                              ra.alignment_level === 'strong'
                                ? 'bg-emerald-100 text-emerald-800'
                                : ra.alignment_level === 'partial'
                                  ? 'bg-amber-100 text-amber-800'
                                  : 'bg-slate-200 text-slate-700'
                            }`}
                          >
                            {ra.alignment_level.replace('_', ' ')}
                          </span>
                        </div>
                        <p className="mt-1.5 text-xs text-slate-600">{ra.evidence_or_gap}</p>
                      </div>
                    ))
                  ) : (
                    <p className="text-sm text-slate-500">No responsibility alignment items returned.</p>
                  )}
                </div>
              </div>
            </>
          )}
        </div>
      )}

      {activeTab === 'sections' && (
        <div className="space-y-6">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <h3 className="text-lg font-semibold text-slate-900">
              Section Analysis (Experience, Education & Structure)
            </h3>
            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              {analysis.detected_sections?.length ? (
                analysis.detected_sections.map((sec, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-slate-100 bg-slate-50/70 p-4"
                  >
                    <div className="flex items-center justify-between gap-2">
                      <p className="text-sm font-semibold text-slate-900">{sec.section_name}</p>
                      <span
                        className={`rounded-full px-2.5 py-0.5 text-[11px] font-medium capitalize ${
                          sec.status === 'detected'
                            ? 'bg-emerald-100 text-emerald-800'
                            : sec.status === 'weak_or_unclear'
                              ? 'bg-amber-100 text-amber-800'
                              : 'bg-slate-200 text-slate-700'
                        }`}
                      >
                        {sec.status.replaceAll('_', ' ')}
                      </span>
                    </div>
                    <p className="mt-2 text-xs leading-relaxed text-slate-600">{sec.feedback}</p>
                  </div>
                ))
              ) : (
                <p className="text-sm text-slate-500">No section breakdown was returned.</p>
              )}
            </div>
          </div>

          {analysis.formatting_readability_notes?.length > 0 && (
            <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
              <h3 className="text-base font-semibold text-slate-900">
                Formatting & Readability Notes
              </h3>
              <ul className="mt-3 list-disc space-y-1.5 pl-5 text-sm text-slate-700">
                {analysis.formatting_readability_notes.map((note, idx) => (
                  <li key={idx}>{note}</li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}

      {activeTab === 'bullets' && (
        <div className="space-y-4">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
            <div className="flex items-center gap-2">
              <Sparkles className="h-5 w-5 text-indigo-600" />
              <h3 className="text-lg font-semibold text-slate-900">
                AI-Improved Resume Bullet Points
              </h3>
            </div>
            <p className="mt-1 text-xs text-slate-500">
              Rewrites preserve your original tools, roles, and facts, using placeholders wherever a verified metric is missing.
            </p>

            <div className="mt-4 space-y-4">
              {analysis.bullet_rewrites?.length ? (
                analysis.bullet_rewrites.map((b, idx) => (
                  <div
                    key={idx}
                    className="rounded-xl border border-indigo-100 bg-gradient-to-r from-slate-50 to-indigo-50/30 p-4"
                  >
                    <p className="text-xs font-semibold text-slate-500 uppercase">
                      Bullet {idx + 1}
                    </p>
                    <div className="mt-2 grid gap-4 md:grid-cols-2">
                      <div>
                        <p className="text-xs font-semibold text-slate-600">Original</p>
                        <p className="mt-1 text-sm text-slate-700">{b.original_bullet}</p>
                      </div>
                      <div>
                        <p className="text-xs font-semibold text-indigo-700">Suggested Revision</p>
                        <p className="mt-1 text-sm font-medium text-slate-900">
                          {b.improved_bullet}
                        </p>
                      </div>
                    </div>
                    <p className="mt-3 text-xs text-slate-500">
                      <span className="font-medium text-slate-700">Factuality note:</span>{' '}
                      {b.factuality_note}
                    </p>
                  </div>
                ))
              ) : (
                <p className="text-sm text-slate-500">
                  No bullet rewrites were generated for this input.
                </p>
              )}
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
