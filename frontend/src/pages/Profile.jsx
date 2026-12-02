import { useState } from 'react';
import { CheckCircle2, Monitor, Moon, Sun } from 'lucide-react';
import AppLayout from '../components/AppLayout';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { authApi } from '../services/api';

export default function Profile() {
  const { user, updateUserState } = useAuth();
  const { themeMode, systemScheme, setThemeMode } = useTheme();

  const [name, setName] = useState(user?.name || '');
  const [college, setCollege] = useState(user?.college || '');
  const [branch, setBranch] = useState(user?.branch || '');
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');

  const handleSave = async (e) => {
    e.preventDefault();
    setSaving(true);
    setSavedMsg('');
    setError('');
    try {
      const res = await authApi.updateProfile({ name, college, branch });
      updateUserState(res.data.user);
      setSavedMsg('Profile updated successfully.');
    } catch (err) {
      setError(err.response?.data?.error || 'Could not update profile.');
    } finally {
      setSaving(false);
    }
  };

  const themeOptions = [
    {
      id: 'system',
      label: `System (Currently ${systemScheme})`,
      icon: Monitor,
    },
    { id: 'light', label: 'Light', icon: Sun },
    { id: 'dark', label: 'Dark', icon: Moon },
  ];

  return (
    <AppLayout title="Profile & Preferences" subtitle="Manage your student account and theme">
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <form onSubmit={handleSave} className="lg:col-span-7 surface-card rounded-2xl p-6 space-y-4">
          <h2 className="text-base font-bold text-main">Student Information</h2>

          {savedMsg && (
            <div className="p-3 rounded-xl bg-emerald-500/12 text-emerald-700 dark:text-emerald-300 text-sm flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" /> {savedMsg}
            </div>
          )}
          {error && (
            <div className="p-3 rounded-xl bg-rose-500/12 text-rose-600 dark:text-rose-300 text-sm">
              {error}
            </div>
          )}

          <div>
            <label htmlFor="prof-email" className="block text-xs font-semibold text-muted mb-1">
              Email Address
            </label>
            <input
              id="prof-email"
              type="email"
              disabled
              value={user?.email || ''}
              className="surface-subtle w-full px-3.5 py-2.5 rounded-xl text-sm opacity-75"
            />
          </div>

          <div>
            <label htmlFor="prof-name" className="block text-xs font-semibold text-muted mb-1">
              Full Name
            </label>
            <input
              id="prof-name"
              type="text"
              required
              minLength={2}
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label htmlFor="prof-college" className="block text-xs font-semibold text-muted mb-1">
                College
              </label>
              <input
                id="prof-college"
                type="text"
                value={college}
                onChange={(e) => setCollege(e.target.value)}
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
            <div>
              <label htmlFor="prof-branch" className="block text-xs font-semibold text-muted mb-1">
                Branch / Department
              </label>
              <input
                id="prof-branch"
                type="text"
                value={branch}
                onChange={(e) => setBranch(e.target.value)}
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition cursor-pointer"
          >
            {saving ? 'Saving…' : 'Save Changes'}
          </button>
        </form>

        <div className="lg:col-span-5 surface-card rounded-2xl p-6 space-y-4">
          <div>
            <h2 className="text-base font-bold text-main">Appearance</h2>
            <p className="text-xs text-muted mt-0.5">
              Choose how AI Interview Simulator adapts its color scheme.
            </p>
          </div>

          <div className="space-y-2.5">
            {themeOptions.map(({ id, label, icon: Icon }) => (
              <button
                key={id}
                type="button"
                onClick={() => setThemeMode(id)}
                className={`w-full flex items-center justify-between px-4 py-3 rounded-xl border text-sm font-medium transition cursor-pointer ${
                  themeMode === id
                    ? 'bg-indigo-600 text-white border-indigo-600'
                    : 'surface-subtle text-main hover:border-indigo-400'
                }`}
              >
                <span className="flex items-center gap-2.5">
                  <Icon className="w-4 h-4" />
                  {label}
                </span>
                {themeMode === id && <CheckCircle2 className="w-4 h-4" />}
              </button>
            ))}
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
