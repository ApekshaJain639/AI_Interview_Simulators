import { Link } from 'react-router-dom';
import { Moon, Sun } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import RobotMascot from './RobotMascot';

export default function Navbar() {
  const { isAuthenticated } = useAuth();
  const { resolvedScheme, toggleTheme } = useTheme();

  return (
    <header className="sticky top-0 z-30 border-b border-subtle backdrop-blur-md bg-[var(--bg-card)]/90">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <Link to="/" className="flex items-center gap-2.5 group">
          <RobotMascot size={36} />
          <span className="font-bold text-base sm:text-lg tracking-tight text-main leading-tight">
            AI Interview <span className="text-indigo-600 dark:text-indigo-400">Simulator</span>
          </span>
        </Link>

        <nav className="hidden md:flex items-center gap-7 text-sm font-medium text-muted">
          <a href="#features" className="hover:text-main transition">
            Features
          </a>
          <a href="#how-it-works" className="hover:text-main transition">
            How It Works
          </a>
          <a href="#evaluation" className="hover:text-main transition">
            Evaluation Rubric
          </a>
        </nav>

        <div className="flex items-center gap-2.5">
          <button
            type="button"
            onClick={toggleTheme}
            aria-label={
              resolvedScheme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'
            }
            title={resolvedScheme === 'dark' ? 'Switch to light theme' : 'Switch to dark theme'}
            className="p-2 rounded-xl surface-subtle text-muted hover:text-main transition cursor-pointer"
          >
            {resolvedScheme === 'dark' ? (
              <Sun className="w-4 h-4 text-amber-400" />
            ) : (
              <Moon className="w-4 h-4 text-indigo-600" />
            )}
          </button>

          {isAuthenticated ? (
            <Link
              to="/dashboard"
              className="px-4 py-2 rounded-xl text-sm font-semibold bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm transition"
            >
              Dashboard
            </Link>
          ) : (
            <>
              <Link
                to="/login"
                className="px-4 py-2 rounded-xl text-sm font-semibold surface-subtle text-main hover:opacity-90 transition"
              >
                Login
              </Link>
              <Link
                to="/register"
                className="px-4 py-2 rounded-xl text-sm font-semibold bg-indigo-600 hover:bg-indigo-700 text-white shadow-sm transition"
              >
                Get Started
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  );
}
