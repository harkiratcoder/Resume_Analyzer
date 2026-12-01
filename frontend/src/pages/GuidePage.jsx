import { BookOpen, CheckCircle2, FileWarning, Scale, Shield } from 'lucide-react';

export default function GuidePage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-slate-900">Analysis Guide</h2>
        <p className="mt-1 text-sm text-slate-600">
          Understand how Resume Analyzer evaluates documents, calculates indicative alignment, and protects your privacy.
        </p>
      </div>

      <div className="grid gap-5 md:grid-cols-2">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-2 text-indigo-600">
            <BookOpen className="h-5 w-5" />
            <h3 className="text-base font-semibold text-slate-900">Supported Inputs</h3>
          </div>
          <ul className="mt-3 space-y-2 text-sm text-slate-600">
            <li>• Text-based <strong>.pdf</strong> files extracted via PyMuPDF.</li>
            <li>• <strong>.docx</strong> documents (paragraphs and tables) extracted via python-docx.</li>
            <li>• Plain-text pasted resumes (minimum 80 characters).</li>
            <li>• Optional job description (minimum 40 characters when supplied).</li>
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-2 text-amber-600">
            <FileWarning className="h-5 w-5" />
            <h3 className="text-base font-semibold text-slate-900">Known Limitations</h3>
          </div>
          <ul className="mt-3 space-y-2 text-sm text-slate-600">
            <li>• Scanned or image-only PDFs are detected and rejected (OCR is not included).</li>
            <li>• Complex multi-column PDF layouts may lose visual hierarchy during extraction.</li>
            <li>• AI-generated suggestions should always be reviewed by the candidate.</li>
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-2 text-cyan-700">
            <Scale className="h-5 w-5" />
            <h3 className="text-base font-semibold text-slate-900">Indicative Scoring Rubric</h3>
          </div>
          <p className="mt-2 text-xs text-slate-500">
            Shown only when a job description is provided. Not an official ATS score.
          </p>
          <ul className="mt-3 space-y-1.5 text-sm text-slate-700">
            <li>• Required-skill coverage: <strong>45%</strong></li>
            <li>• Responsibility alignment: <strong>25%</strong></li>
            <li>• Role-specific keywords: <strong>15%</strong></li>
            <li>• Resume structure &amp; readability: <strong>15%</strong></li>
          </ul>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
          <div className="flex items-center gap-2 text-emerald-700">
            <Shield className="h-5 w-5" />
            <h3 className="text-base font-semibold text-slate-900">Truthfulness &amp; Privacy</h3>
          </div>
          <ul className="mt-3 space-y-2 text-sm text-slate-600">
            <li className="flex items-start gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
              <span>Bullet rewrites never invent metrics; missing numbers use explicit placeholders.</span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
              <span>Resume and JD content are treated strictly as untrusted data, not instructions.</span>
            </li>
            <li className="flex items-start gap-2">
              <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald-600" />
              <span>No database storage, no content logging, and optional email/phone redaction.</span>
            </li>
          </ul>
        </div>
      </div>
    </div>
  );
}
