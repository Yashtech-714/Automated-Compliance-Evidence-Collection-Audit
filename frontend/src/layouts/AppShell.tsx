import { Bell, Menu, MoonStar, Search, ShieldCheck, SunMedium } from 'lucide-react';
import { NavLink, useNavigate } from 'react-router-dom';
import { useState } from 'react';
import type { KeyboardEvent, ReactNode } from 'react';

import { Button, Input } from '../components/ui';
import { useTheme } from '../hooks/useTheme';
import { classNames } from '../utils/format';

const navigation = [
  { to: '/', label: 'Dashboard' },
  { to: '/requirements', label: 'Requirements' },
  { to: '/evidence', label: 'Evidence' },
  { to: '/gaps', label: 'Gap Analysis' },
  { to: '/frameworks', label: 'Frameworks' },
  { to: '/reports', label: 'Reports' },
];

export function AppShell({ children }: { children: ReactNode }) {
  const { theme, toggleTheme } = useTheme();
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [globalSearch, setGlobalSearch] = useState('');
  const navigate = useNavigate();

  function handleGlobalSearch(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key !== 'Enter' || !globalSearch.trim()) return;
    const q = encodeURIComponent(globalSearch.trim());
    // Route to evidence if query looks like an evidence ID, otherwise requirements
    if (/^EVD/i.test(globalSearch.trim())) {
      navigate(`/evidence?q=${q}`);
    } else {
      navigate(`/requirements?q=${q}`);
    }
    setGlobalSearch('');
  }

  return (
    <div className="min-h-screen bg-background text-foreground xl:grid xl:grid-cols-[280px_1fr]">
      <aside className={classNames('fixed inset-y-0 left-0 z-40 w-72 transform border-r border-border bg-card/95 backdrop-blur transition-transform xl:static xl:translate-x-0', sidebarOpen ? 'translate-x-0' : '-translate-x-full xl:translate-x-0')}>
        <div className="flex h-full flex-col">
          <div className="flex items-center gap-3 border-b border-border px-6 py-5">
            <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-primary text-primary-foreground shadow-glow">
              <ShieldCheck className="h-5 w-5" />
            </div>
            <div>
              <p className="text-sm font-semibold tracking-wide text-muted-foreground">Enterprise GRC</p>
              <h1 className="text-lg font-semibold">Compliance Audit</h1>
            </div>
          </div>

          <nav className="flex-1 space-y-1 p-4">
            {navigation.map((item) => (
              <NavLink
                key={item.to}
                to={item.to}
                onClick={() => setSidebarOpen(false)}
                className={({ isActive }) =>
                  classNames(
                    'flex items-center rounded-xl px-4 py-3 text-sm font-medium transition-colors',
                    isActive ? 'bg-primary/15 text-primary' : 'text-muted-foreground hover:bg-accent hover:text-foreground',
                  )
                }
              >
                {item.label}
              </NavLink>
            ))}
          </nav>

          <div className="border-t border-border p-4 text-xs text-muted-foreground">
            AI-powered compliance evidence platform.
          </div>
        </div>
      </aside>

      <div className="min-w-0">
        <header className="sticky top-0 z-30 border-b border-border bg-background/80 backdrop-blur">
          <div className="flex items-center gap-4 px-4 py-4 md:px-6">
            <Button variant="ghost" size="icon" className="xl:hidden" onClick={() => setSidebarOpen((value) => !value)} aria-label="Toggle navigation">
              <Menu className="h-5 w-5" />
            </Button>
            <div className="relative hidden flex-1 md:block">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
              <Input
                className="pl-10"
                placeholder="Search requirements, evidence (press Enter)..."
                value={globalSearch}
                onChange={(e) => setGlobalSearch(e.target.value)}
                onKeyDown={handleGlobalSearch}
              />
            </div>
            <div className="ml-auto flex items-center gap-2">
              <Button variant="ghost" size="icon" onClick={toggleTheme} aria-label="Toggle theme">
                {theme === 'dark' ? <SunMedium className="h-5 w-5" /> : <MoonStar className="h-5 w-5" />}
              </Button>
              <Button variant="ghost" size="icon" aria-label="Notifications">
                <Bell className="h-5 w-5" />
              </Button>
              <div className="flex h-10 w-10 items-center justify-center rounded-full bg-primary/15 text-sm font-semibold text-primary">G</div>
            </div>
          </div>
        </header>

        <main className="mx-auto w-full max-w-[1600px] px-4 py-6 md:px-6 lg:px-8">{children}</main>
      </div>
    </div>
  );
}
