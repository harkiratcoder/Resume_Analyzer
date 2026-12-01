import { ArrowRight, FileCheck2, ShieldCheck, Sparkles } from 'lucide-react';

const STEPS = [
  {
    step: '01',
    title: 'Upload or Paste Resume',
    description:
      'Submit a text-based PDF, DOCX file, or pasted resume text. Files are validated safely and never stored permanently.',
    icon: FileCheck2,
  },
  {
    step: '02',
    title: 'Optional Job Description & Privacy',
    description:
      'Optionally paste a target job description for role alignment, and toggle basic email/phone redaction before AI analysis.',
    icon: ShieldCheck,
  },
  {
    step: '03',
    title: 'Grounded Feedback & Export',
    description:
      'Review categorized skills, section feedback, truthful bullet improvements, and download PDF or JSON reports.',
    icon: Sparkles,
  },
];

export default function OverviewPage({ onStartAnalyze }) {
  return (
    <div className="space-y-8">
      <div className="rounded-3xl border border-indigo-100 bg-gradient-to-br from-white via-violet-50/70 to-cyan-50/80 p-8 shadow-sm sm:p-10">
        <span className="inline-flex items-center gap-1.5 rounded-full border border-indigo-200 bg-white px-3 py-1 text-xs font-semibold text-indigo-700">
          <Sparkles className="h-3.5 w-3.5" />
          AI-Powered Career Coaching
        </span>
        <h2 className="mt-4 text-3xl font-bold tracking-tight text-slate-900 sm:text-4xl">
          Welcome to Resume Analyzer
        </h2>
        <p className="mt-3 max-w-2xl text-base leading-relaxed text-slate-600">
          Get clear, evidence-based feedback on your resume structure, technical and soft skills,
          experience impact, and optional alignment with a target job description — without fabricated metrics or black-box scoring.
        </p>

        <div className="mt-7">
          <button
            type="button"
            onClick={onStartAnalyze}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 px-6 py-3 text-sm font-semibold text-white shadow-sm transition hover:opacity-95"
          >
            Analyze Resume
            <ArrowRight className="h-4 w-4" />
          </button>
        </div>
      </div>

      <div>
        <h3 className="text-lg font-semibold text-slate-900">How the Analysis Workflow Works</h3>
        <div className="mt-4 grid gap-5 md:grid-cols-3">
          {STEPS.map((item) => {
            const Icon = item.icon;
            return (
              <div
                key={item.step}
                className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs transition hover:border-indigo-200"
              >
                <div className="flex items-center justify-between">
                  <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-indigo-50 text-indigo-600">
                    <Icon className="h-5 w-5" />
                  </div>
                  <span className="text-xs font-bold text-slate-400">STEP {item.step}</span>
                </div>
                <h4 className="mt-4 text-base font-semibold text-slate-900">{item.title}</h4>
                <p className="mt-2 text-sm leading-relaxed text-slate-600">{item.description}</p>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
