import { useRef, useState } from 'react';
import {
  AlertCircle,
  FileUp,
  Loader2,
  Shield,
  Sparkles,
  Trash2,
} from 'lucide-react';
import ResultsDashboard from '../components/ResultsDashboard';
import { analyzeResume } from '../services/api';

export default function AnalyzePage({
  health,
  redactContacts,
  setRedactContacts,
  demoMode,
  setDemoMode,
  demoIncludeJd,
  setDemoIncludeJd,
  report,
  setReport,
}) {
  const [inputMode, setInputMode] = useState('upload');
  const [selectedFile, setSelectedFile] = useState(null);
  const [resumeText, setResumeText] = useState('');
  const [jdText, setJdText] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [isDragging, setIsDragging] = useState(false);
  const fileInputRef = useRef(null);

  const maxUploadMb = health?.max_upload_mb ?? 10;
  const isConfigured = Boolean(health?.configured);

  const validateAndSelectFile = (file) => {
    setError('');
    if (!file) {
      setSelectedFile(null);
      return;
    }
    const lower = file.name.toLowerCase();
    if (!lower.endsWith('.pdf') && !lower.endsWith('.docx')) {
      setError('Unsupported file type. Please upload a .pdf or .docx file, or paste your resume text.');
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }
    if (file.size === 0) {
      setError(
        'The selected file is empty (0 bytes). If you selected a shortcut from Windows "Home / Recent" or an unsynced OneDrive folder, please choose the actual file from Downloads or a local folder—or use Paste Resume Text.'
      );
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }
    if (file.size > maxUploadMb * 1024 * 1024) {
      setError(`File exceeds the maximum allowed size of ${maxUploadMb} MB.`);
      setSelectedFile(null);
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }
    setSelectedFile(file);
  };

  const handleFileChange = (e) => {
    validateAndSelectFile(e.target.files?.[0]);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setIsDragging(false);
    validateAndSelectFile(e.dataTransfer.files?.[0]);
  };

  const handleClear = () => {
    setSelectedFile(null);
    setResumeText('');
    setJdText('');
    setError('');
    setReport(null);
    if (fileInputRef.current) fileInputRef.current.value = '';
  };

  const handleAnalyze = async () => {
    setError('');
    if (!demoMode) {
      if (inputMode === 'upload' && !selectedFile) {
        setError('Please select a PDF or DOCX resume file, or switch to Paste Resume Text.');
        return;
      }
      if (inputMode === 'paste' && !resumeText.trim()) {
        setError('Please paste your resume text before running analysis.');
        return;
      }
    }

    setLoading(true);
    try {
      const result = await analyzeResume({
        file: inputMode === 'upload' ? selectedFile : null,
        resumeText: inputMode === 'paste' ? resumeText : '',
        jdText,
        redactContacts,
        demoMode,
        demoIncludeJd,
      });
      setReport(result);
    } catch (err) {
      setError(err.message || 'Analysis failed. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-slate-900">Analyze Resume</h2>
        <p className="mt-1 text-sm text-slate-600">
          Upload a PDF or DOCX resume (or paste text), optionally add a job description, and review grounded AI feedback.
        </p>
      </div>

      {/* Privacy Notice */}
      <div className="flex items-start gap-3 rounded-2xl border border-indigo-100 bg-gradient-to-r from-indigo-50/70 to-cyan-50/70 p-4 text-sm text-slate-700">
        <Shield className="mt-0.5 h-5 w-5 shrink-0 text-indigo-600" />
        <div>
          <p className="font-semibold text-slate-900">Privacy Notice</p>
          <p className="mt-0.5 text-xs leading-relaxed text-slate-600">
            When live analysis runs, extracted resume and job description text is sent to the backend&apos;s configured Google Gemini API. Resumes are kept in memory for your current session only and are never saved to a database.
          </p>
        </div>
      </div>

      {!isConfigured && !demoMode && health?.status === 'ok' && (
        <div className="flex items-start gap-3 rounded-2xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-900">
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-amber-600" />
          <div>
            <p className="font-semibold">Gemini API Key Not Configured</p>
            <p className="mt-0.5 text-xs">
              Add <code className="rounded bg-amber-100 px-1 py-0.5">GEMINI_API_KEY</code> to your root{' '}
              <code className="rounded bg-amber-100 px-1 py-0.5">.env</code> file and restart the backend, or enable{' '}
              <strong>Demo Mode</strong> below to explore with synthetic sample data.
            </p>
          </div>
        </div>
      )}

      {/* Input Grid */}
      <div className="grid gap-6 lg:grid-cols-2">
        {/* Left: Resume Input */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-base font-semibold text-slate-900">1. Resume Input</h3>
            <div className="inline-flex rounded-xl bg-slate-100 p-1 text-xs font-medium">
              <button
                type="button"
                onClick={() => setInputMode('upload')}
                className={`rounded-lg px-3 py-1.5 transition ${
                  inputMode === 'upload'
                    ? 'bg-white text-indigo-700 shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Upload PDF / DOCX
              </button>
              <button
                type="button"
                onClick={() => setInputMode('paste')}
                className={`rounded-lg px-3 py-1.5 transition ${
                  inputMode === 'paste'
                    ? 'bg-white text-indigo-700 shadow-2xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Paste Resume Text
              </button>
            </div>
          </div>

          {inputMode === 'upload' ? (
            <div className="mt-4">
              <label
                onDragOver={(e) => {
                  e.preventDefault();
                  setIsDragging(true);
                }}
                onDragLeave={() => setIsDragging(false)}
                onDrop={handleDrop}
                className={`flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed px-4 py-8 text-center transition ${
                  isDragging
                    ? 'border-indigo-500 bg-indigo-50'
                    : 'border-indigo-200 bg-indigo-50/30 hover:border-indigo-400 hover:bg-indigo-50/60'
                }`}
              >
                <FileUp className="h-8 w-8 text-indigo-600" />
                <span className="mt-2 text-sm font-medium text-slate-800">
                  {selectedFile ? selectedFile.name : 'Click to choose a .pdf or .docx resume'}
                </span>
                <span className="mt-1 text-xs text-slate-500">
                  Maximum file size: {maxUploadMb} MB (text-based PDF or DOCX; scanned PDFs are not OCR-processed)
                </span>
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.docx"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>

              {selectedFile && (
                <div className="mt-3 flex items-center justify-between rounded-xl bg-slate-50 px-3.5 py-2 text-xs text-slate-700">
                  <span className="truncate font-medium">
                    Selected: {selectedFile.name} ({(selectedFile.size / 1024).toFixed(1)} KB)
                  </span>
                  <button
                    type="button"
                    onClick={() => {
                      setSelectedFile(null);
                      if (fileInputRef.current) fileInputRef.current.value = '';
                    }}
                    className="ml-2 inline-flex items-center gap-1 text-rose-600 hover:text-rose-700"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                    Remove
                  </button>
                </div>
              )}
            </div>
          ) : (
            <div className="mt-4">
              <textarea
                value={resumeText}
                onChange={(e) => setResumeText(e.target.value)}
                rows={9}
                placeholder="Paste your plain-text resume content here (at least 80 characters)..."
                className="w-full rounded-xl border border-slate-200 bg-slate-50/50 p-3.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-indigo-400 focus:bg-white focus:outline-none"
              />
            </div>
          )}
        </div>

        {/* Right: Optional Job Description */}
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-xs">
          <h3 className="text-base font-semibold text-slate-900">
            2. Job Description (Optional)
          </h3>
          <p className="mt-1 text-xs text-slate-500">
            Paste a target job description to unlock skill-gap analysis, responsibility alignment, and an indicative match estimate. Leave blank for a resume-only review.
          </p>
          <textarea
            value={jdText}
            onChange={(e) => setJdText(e.target.value)}
            rows={9}
            placeholder="Optional: paste job description here..."
            className="mt-3 w-full rounded-xl border border-slate-200 bg-slate-50/50 p-3.5 text-sm text-slate-800 placeholder:text-slate-400 focus:border-indigo-400 focus:bg-white focus:outline-none"
          />
        </div>
      </div>

      {/* Controls & Analyze Button */}
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-4 shadow-xs">
        <div className="flex flex-wrap items-center gap-5 text-sm">
          <label className="flex cursor-pointer items-center gap-2 text-slate-700">
            <input
              type="checkbox"
              checked={redactContacts}
              onChange={(e) => setRedactContacts(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
            />
            <span>Redact emails &amp; phone numbers</span>
          </label>

          <label className="flex cursor-pointer items-center gap-2 text-slate-700">
            <input
              type="checkbox"
              checked={demoMode}
              onChange={(e) => setDemoMode(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
            />
            <span>Demo Mode (Synthetic Data)</span>
          </label>

          {demoMode && (
            <label className="flex cursor-pointer items-center gap-2 text-xs text-slate-600">
              <input
                type="checkbox"
                checked={demoIncludeJd}
                onChange={(e) => setDemoIncludeJd(e.target.checked)}
                className="h-3.5 w-3.5 rounded border-slate-300 text-indigo-600"
              />
              <span>Include sample JD in demo</span>
            </label>
          )}
        </div>

        <div className="flex items-center gap-3">
          {(selectedFile || resumeText || jdText || report) && (
            <button
              type="button"
              onClick={handleClear}
              className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-600 transition hover:bg-slate-50"
            >
              Clear
            </button>
          )}
          <button
            type="button"
            onClick={handleAnalyze}
            disabled={loading || (!isConfigured && !demoMode)}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-indigo-600 to-cyan-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition hover:opacity-95 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? (
              <>
                <Loader2 className="h-4 w-4 animate-spin" />
                Analyzing...
              </>
            ) : (
              <>
                <Sparkles className="h-4 w-4" />
                {demoMode ? 'Load Demo Analysis' : 'Analyze Resume'}
              </>
            )}
          </button>
        </div>
      </div>

      {redactContacts && (
        <p className="text-xs text-slate-500">
          Note: Basic redaction masks common email and phone formats before calling the AI provider, but automated redaction may be incomplete.
        </p>
      )}

      {error && (
        <div className="flex items-start gap-3 rounded-2xl border border-rose-200 bg-rose-50 px-4 py-3.5 text-sm text-rose-900">
          <AlertCircle className="mt-0.5 h-5 w-5 shrink-0 text-rose-600" />
          <span>{error}</span>
        </div>
      )}

      {report ? (
        <ResultsDashboard report={report} onClear={handleClear} />
      ) : (
        !loading && (
          <div className="rounded-2xl border border-dashed border-slate-200 bg-white/60 p-8 text-center text-sm text-slate-500">
            Upload a resume or paste your resume text above, then click{' '}
            <strong className="text-slate-700">Analyze Resume</strong> to view structured feedback.
          </div>
        )
      )}
    </div>
  );
}
