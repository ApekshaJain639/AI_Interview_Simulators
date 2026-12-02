import { createContext, useCallback, useContext, useEffect, useState } from 'react';

const ThemeContext = createContext(null);
const STORAGE_KEY = 'color-scheme';

function getSystemScheme() {
  if (typeof window === 'undefined' || !window.matchMedia) return 'light';
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
}

function getStoredOverride() {
  try {
    const val = localStorage.getItem(STORAGE_KEY);
    return val === 'light' || val === 'dark' ? val : null;
  } catch {
    return null;
  }
}

function applyMetaColorScheme(override) {
  const meta = document.querySelector('meta[name="color-scheme"]');
  if (meta) {
    meta.setAttribute('content', override ?? 'light dark');
  }
}

export function ThemeProvider({ children }) {
  const [override, setOverride] = useState(() => getStoredOverride());
  const [systemScheme, setSystemScheme] = useState(() => getSystemScheme());

  const resolvedScheme = override ?? systemScheme;

  useEffect(() => {
    applyMetaColorScheme(override);
  }, [override]);

  useEffect(() => {
    if (!window.matchMedia) return undefined;
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    const handleMediaChange = (e) => {
      // Never delete a stored override when system scheme changes to match it
      setSystemScheme(e.matches ? 'dark' : 'light');
    };
    mq.addEventListener('change', handleMediaChange);

    const handleStorage = (e) => {
      if (e.key === STORAGE_KEY) {
        setOverride(e.newValue === 'light' || e.newValue === 'dark' ? e.newValue : null);
      }
    };
    window.addEventListener('storage', handleStorage);

    return () => {
      mq.removeEventListener('change', handleMediaChange);
      window.removeEventListener('storage', handleStorage);
    };
  }, []);

  // Two-state header toggle: switches to opposite of currently rendered scheme,
  // and removes the stored value when returning to match system preference.
  const toggleTheme = useCallback(() => {
    const target = resolvedScheme === 'dark' ? 'light' : 'dark';
    const currentSys = getSystemScheme();
    try {
      if (target === currentSys) {
        localStorage.removeItem(STORAGE_KEY);
        setOverride(null);
      } else {
        localStorage.setItem(STORAGE_KEY, target);
        setOverride(target);
      }
    } catch {
      setOverride(target === currentSys ? null : target);
    }
  }, [resolvedScheme]);

  // Explicit 3-state setter for Profile/Settings surface ('system' | 'light' | 'dark')
  const setThemeMode = useCallback((mode) => {
    try {
      if (mode === 'system') {
        localStorage.removeItem(STORAGE_KEY);
        setOverride(null);
      } else if (mode === 'light' || mode === 'dark') {
        localStorage.setItem(STORAGE_KEY, mode);
        setOverride(mode);
      }
    } catch {
      setOverride(mode === 'system' ? null : mode);
    }
  }, []);

  return (
    <ThemeContext.Provider
      value={{
        override,
        systemScheme,
        resolvedScheme,
        themeMode: override ?? 'system',
        toggleTheme,
        setThemeMode,
      }}
    >
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be used inside ThemeProvider');
  return ctx;
}
