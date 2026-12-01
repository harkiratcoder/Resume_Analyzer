import { useCallback, useEffect, useState } from 'react';
import { Menu } from 'lucide-react';
import Sidebar from './components/Sidebar';
import AnalyzePage from './pages/AnalyzePage';
import GuidePage from './pages/GuidePage';
import OverviewPage from './pages/OverviewPage';
import SettingsPage from './pages/SettingsPage';
import { fetchHealth } from './services/api';

export default function App() {
  const [activePage, setActivePage] = useState('overview');
  const [mobileOpen, setMobileOpen] = useState(false);
  const [health, setHealth] = useState(null);
  const [redactContacts, setRedactContacts] = useState(true);
  const [demoMode, setDemoMode] = useState(false);
  const [demoIncludeJd, setDemoIncludeJd] = useState(true);
  const [report, setReport] = useState(null);

  const loadHealth = useCallback(async () => {
    try {
      const data = await fetchHealth();
      setHealth(data);
    } catch {
      setHealth({ status: 'offline', configured: false });
    }
  }, []);

  useEffect(() => {
    loadHealth();
  }, [loadHealth]);

  return (
    <div className="flex min-h-screen bg-gradient-to-br from-slate-50 via-violet-50/30 to-cyan-50/40 text-slate-900">
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        health={health}
        mobileOpen={mobileOpen}
        onCloseMobile={() => setMobileOpen(false)}
      />

      <div className="flex min-w-0 flex-1 flex-col">
        {/* Mobile Header */}
        <header className="flex items-center justify-between border-b border-indigo-100 bg-white/80 px-4 py-3 backdrop-blur-sm lg:hidden">
          <div>
            <p className="text-sm font-bold text-slate-900">Resume Analyzer</p>
            <p className="text-[11px] text-slate-500">
              AI-powered resume analysis and improvement.
            </p>
          </div>
          <button
            type="button"
            onClick={() => setMobileOpen(true)}
            className="rounded-xl border border-slate-200 p-2 text-slate-700 hover:bg-slate-50"
            aria-label="Open navigation"
          >
            <Menu className="h-5 w-5" />
          </button>
        </header>

        <main className="mx-auto w-full max-w-6xl flex-1 px-4 py-6 sm:px-8 sm:py-8">
          {activePage === 'overview' && (
            <OverviewPage onStartAnalyze={() => setActivePage('analyze')} />
          )}
          {activePage === 'analyze' && (
            <AnalyzePage
              health={health}
              redactContacts={redactContacts}
              setRedactContacts={setRedactContacts}
              demoMode={demoMode}
              setDemoMode={setDemoMode}
              demoIncludeJd={demoIncludeJd}
              setDemoIncludeJd={setDemoIncludeJd}
              report={report}
              setReport={setReport}
            />
          )}
          {activePage === 'guide' && <GuidePage />}
          {activePage === 'settings' && (
            <SettingsPage
              health={health}
              onRefreshHealth={loadHealth}
              redactContacts={redactContacts}
              setRedactContacts={setRedactContacts}
              demoMode={demoMode}
              setDemoMode={setDemoMode}
            />
          )}
        </main>
      </div>
    </div>
  );
}
