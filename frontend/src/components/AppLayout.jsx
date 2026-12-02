import { useState } from 'react';
import { Link } from 'react-router-dom';
import { Menu, Moon, Sun } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import Sidebar from './Sidebar';

export default function AppLayout({ title, subtitle, children }) {
  const { user } = useAuth();
  const { resolvedScheme, toggleTheme } = useTheme();
  const [mobileOpen, setMobileOpen] = useState(false);

  const initials = (user?.name || 'ST')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  return (
    <div className="min-h-screen flex surface-app">
      <Sidebar mobileOpen={mobileOpen} onClose={() => setMobileOpen(false)} />

      <div className="flex-1 min-w-0 flex flex-col">
        <header className="h-16 px-4 sm:px-8 border-b border-subtle bg-[var(--bg-card)]/90 backdrop-blur-md flex items-center justify-between gap-4 sticky top-0 z-20">
          <div className="flex items-center gap-3 min-w-0">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              aria-label="Open navigation menu"
              className="lg:hidden p-2 rounded-xl surface-subtle text-main cursor-pointer"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="min-w-0">
              {title && (
                <h1 className="text-lg sm:text-xl font-bold text-main truncate">
                  {title}
                </h1>
              )}
              {subtitle && (
                <p className="text-xs text-muted truncate hidden sm:block">{subtitle}</p>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label={
                resolvedScheme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
              }
              title={
                resolvedScheme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
              }
              className="p-2 rounded-xl surface-subtle text-muted hover:text-main transition cursor-pointer"
            >
              {resolvedScheme === 'dark' ? (
                <Sun className="w-4 h-4 text-amber-400" />
              ) : (
                <Moon className="w-4 h-4 text-indigo-600" />
              )}
            </button>

            <Link
              to="/profile"
              className="flex items-center gap-2.5 pl-1.5 pr-3 py-1 rounded-full surface-subtle hover:opacity-90 transition"
            >
              <span className="w-7 h-7 rounded-full bg-indigo-600 text-white text-xs font-bold flex items-center justify-center">
                {initials}
              </span>
              <span className="text-sm font-medium text-main hidden sm:inline max-w-[140px] truncate">
                {user?.name || 'Student'}
              </span>
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
}
