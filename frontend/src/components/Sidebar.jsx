import {
  BookOpen,
  FileSearch,
  LayoutDashboard,
  Settings,
  Sparkles,
  X,
} from 'lucide-react';

const NAV_ITEMS = [
  { id: 'overview', label: 'Overview', icon: LayoutDashboard },
  { id: 'analyze', label: 'Analyze Resume', icon: FileSearch },
  { id: 'guide', label: 'Analysis Guide', icon: BookOpen },
  { id: 'settings', label: 'Settings', icon: Settings },
];

export default function Sidebar({
  activePage,
  onNavigate,
  health,
  mobileOpen,
  onCloseMobile,
}) {
  return (
    <>
      {mobileOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/30 backdrop-blur-xs lg:hidden"
          onClick={onCloseMobile}
        />
      )}

      <aside
        className={`fixed inset-y-0 left-0 z-40 flex w-72 flex-col border-r border-indigo-100 bg-gradient-to-b from-white via-violet-50/40 to-cyan-50/40 px-4 py-6 transition-transform duration-200 lg:static lg:translate-x-0 ${
          mobileOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-start justify-between px-2">
          <div className="flex items-center gap-3">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-indigo-600 to-cyan-500 text-white shadow-sm">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-base font-bold tracking-tight text-slate-900">
                Resume Analyzer
              </h1>
              <p className="text-xs text-slate-500">
                AI-powered resume analysis and improvement.
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onCloseMobile}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-600 lg:hidden"
            aria-label="Close navigation"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        <nav className="mt-8 flex-1 space-y-1.5">
          {NAV_ITEMS.map((item) => {
            const Icon = item.icon;
            const isActive = activePage === item.id;
            return (
              <button
                key={item.id}
                type="button"
                onClick={() => {
                  onNavigate(item.id);
                  onCloseMobile();
                }}
                className={`flex w-full items-center gap-3 rounded-xl px-3.5 py-2.5 text-sm font-medium transition-all ${
                  isActive
                    ? 'bg-gradient-to-r from-indigo-600 to-cyan-600 text-white shadow-sm'
                    : 'text-slate-600 hover:bg-white/80 hover:text-slate-900'
                }`}
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span>{item.label}</span>
              </button>
            );
          })}
        </nav>

        <div className="mt-6 rounded-xl border border-indigo-100 bg-white/80 p-3.5 text-xs shadow-2xs">
          <div className="flex items-center justify-between">
            <span className="font-semibold text-slate-700">Backend Status</span>
            <span
              className={`inline-flex items-center gap-1.5 rounded-full px-2 py-0.5 font-medium ${
                health?.status === 'ok'
                  ? 'bg-emerald-50 text-emerald-700'
                  : 'bg-amber-50 text-amber-700'
              }`}
            >
              <span
                className={`h-1.5 w-1.5 rounded-full ${
                  health?.status === 'ok' ? 'bg-emerald-500' : 'bg-amber-500'
                }`}
              />
              {health?.status === 'ok' ? 'Connected' : 'Checking'}
            </span>
          </div>
          {health?.model && (
            <p className="mt-1.5 truncate text-slate-500">
              Model: <span className="font-mono text-slate-700">{health.model}</span>
            </p>
          )}
        </div>
      </aside>
    </>
  );
}
