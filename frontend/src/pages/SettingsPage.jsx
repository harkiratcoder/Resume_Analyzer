import { RefreshCw, Server, Shield } from 'lucide-react';

export default function SettingsPage({
  health,
  onRefreshHealth,
  redactContacts,
  setRedactContacts,
  demoMode,
  setDemoMode,
}) {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-slate-900">Settings</h2>
        <p className="mt-1 text-sm text-slate-600">
          Inspect backend configuration status and manage default privacy and demo preferences.
        </p>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <Server className="h-5 w-5 text-indigo-600" />
            <h3 className="text-base font-semibold text-slate-900">Backend &amp; Gemini Configuration</h3>
          </div>
          <button
            type="button"
            onClick={onRefreshHealth}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-700 hover:bg-slate-50"
          >
            <RefreshCw className="h-3.5 w-3.5" />
            Refresh Status
          </button>
        </div>

        <dl className="mt-4 grid gap-4 sm:grid-cols-3">
          <div className="rounded-xl bg-slate-50 p-3.5">
            <dt className="text-xs text-slate-500">API Connection</dt>
            <dd className="mt-1 text-sm font-semibold text-slate-900">
              {health?.status === 'ok' ? 'Connected' : 'Unavailable'}
            </dd>
          </div>
          <div className="rounded-xl bg-slate-50 p-3.5">
            <dt className="text-xs text-slate-500">GEMINI_API_KEY</dt>
            <dd className="mt-1 text-sm font-semibold text-slate-900">
              {health?.configured ? 'Configured (server-side)' : 'Not configured'}
            </dd>
          </div>
          <div className="rounded-xl bg-slate-50 p-3.5">
            <dt className="text-xs text-slate-500">Configured Model</dt>
            <dd className="mt-1 font-mono text-sm font-semibold text-slate-900">
              {health?.model || '—'}
            </dd>
          </div>
        </dl>
      </div>

      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-xs">
        <div className="flex items-center gap-2.5">
          <Shield className="h-5 w-5 text-indigo-600" />
          <h3 className="text-base font-semibold text-slate-900">Analysis Preferences</h3>
        </div>

        <div className="mt-4 space-y-4">
          <label className="flex cursor-pointer items-start gap-3">
            <input
              type="checkbox"
              checked={redactContacts}
              onChange={(e) => setRedactContacts(e.target.checked)}
              className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600"
            />
            <div>
              <p className="text-sm font-medium text-slate-900">
                Redact email addresses and phone numbers before AI call
              </p>
              <p className="text-xs text-slate-500">
                Recommended for privacy. Automated regex redaction may be incomplete for unusual formats.
              </p>
            </div>
          </label>

          <label className="flex cursor-pointer items-start gap-3">
            <input
              type="checkbox"
              checked={demoMode}
              onChange={(e) => setDemoMode(e.target.checked)}
              className="mt-1 h-4 w-4 rounded border-slate-300 text-indigo-600"
            />
            <div>
              <p className="text-sm font-medium text-slate-900">
                Enable Demo Mode (Synthetic Data)
              </p>
              <p className="text-xs text-slate-500">
                Preview the results dashboard with clearly labelled synthetic data without calling the Gemini API.
              </p>
            </div>
          </label>
        </div>
      </div>
    </div>
  );
}
