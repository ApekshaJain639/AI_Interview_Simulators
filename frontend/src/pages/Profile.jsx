import { useEffect, useState } from 'react';
import { CheckCircle2, KeyRound, Monitor, Moon, Sparkles, Sun } from 'lucide-react';
import AppLayout from '../components/AppLayout';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';
import { aiApi, authApi } from '../services/api';

export default function Profile() {
  const { user, updateUserState } = useAuth();
  const { themeMode, systemScheme, setThemeMode } = useTheme();

  const [name, setName] = useState(user?.name || '');
  const [college, setCollege] = useState(user?.college || '');
  const [branch, setBranch] = useState(user?.branch || '');
  const [saving, setSaving] = useState(false);
  const [savedMsg, setSavedMsg] = useState('');
  const [error, setError] = useState('');

  // AI Provider settings
  const [aiStatus, setAiStatus] = useState(null);
  const [aiProvider, setAiProvider] = useState('gemini');
  const [geminiKey, setGeminiKey] = useState('');
  const [openaiKey, setOpenaiKey] = useState('');
  const [ollamaKey, setOllamaKey] = useState('');
  const [ollamaBaseUrl, setOllamaBaseUrl] = useState('https://ollama.com/v1');
  const [ollamaModel, setOllamaModel] = useState('llama3.2');
  const [savingAi, setSavingAi] = useState(false);
  const [aiMsg, setAiMsg] = useState('');
  const [aiErr, setAiErr] = useState('');

  useEffect(() => {
    aiApi
      .getStatus()
      .then((res) => {
        setAiStatus(res.data);
        if (res.data.ai_provider === 'local_nlp') {
          setAiProvider('local');
        } else {
          setAiProvider(res.data.ai_provider || 'gemini');
        }
        if (res.data.ollama_base_url) setOllamaBaseUrl(res.data.ollama_base_url);
        if (res.data.ollama_model) setOllamaModel(res.data.ollama_model);
      })
      .catch(() => {});
  }, []);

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

  const handleSaveAi = async (e) => {
    e.preventDefault();
    setSavingAi(true);
    setAiMsg('');
    setAiErr('');
    try {
      const payload = {
        ai_provider: aiProvider,
        ollama_base_url: ollamaBaseUrl,
        ollama_model: ollamaModel,
      };
      if (geminiKey.trim()) payload.gemini_api_key = geminiKey.trim();
      if (openaiKey.trim()) payload.openai_api_key = openaiKey.trim();
      if (ollamaKey.trim()) payload.ollama_api_key = ollamaKey.trim();

      const res = await aiApi.configure(payload);
      setAiStatus(res.data);
      setGeminiKey('');
      setOpenaiKey('');
      setOllamaKey('');
      setAiMsg(`AI engine updated: active provider is now ${res.data.ai_provider} (${res.data.model}).`);
    } catch (err) {
      setAiErr(err.response?.data?.error || 'Could not update AI configuration.');
    } finally {
      setSavingAi(false);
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
    <AppLayout
      title="Profile & AI Configuration"
      subtitle="Manage your student account, theme, and Gemini / OpenAI / Ollama AI keys"
    >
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

        {/* AI Engine & API Key Configuration */}
        <form onSubmit={handleSaveAi} className="lg:col-span-12 surface-card rounded-2xl p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-base font-bold text-main flex items-center gap-2">
                <KeyRound className="w-4 h-4 text-indigo-500" /> AI Engine Configuration (Gemini / OpenAI / Ollama)
              </h2>
              <p className="text-xs text-muted mt-0.5">
                Keys are saved securely on the Flask backend only. Without an external key, the built-in Local Trained NLP engine runs automatically.
              </p>
            </div>
            {aiStatus && (
              <span className="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300 inline-flex items-center gap-1.5">
                <Sparkles className="w-3.5 h-3.5" />
                Active: {aiStatus.ai_provider} ({aiStatus.model})
              </span>
            )}
          </div>

          {aiMsg && (
            <div className="p-3 rounded-xl bg-emerald-500/12 text-emerald-700 dark:text-emerald-300 text-sm flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4" /> {aiMsg}
            </div>
          )}
          {aiErr && (
            <div className="p-3 rounded-xl bg-rose-500/12 text-rose-600 dark:text-rose-300 text-sm">
              {aiErr}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-4 gap-3">
            {[
              { id: 'gemini', label: 'Google Gemini API' },
              { id: 'openai', label: 'OpenAI API' },
              { id: 'ollama', label: 'Ollama (Local / Cloud)' },
              { id: 'local', label: 'Local Trained NLP (Offline)' },
            ].map((opt) => (
              <button
                key={opt.id}
                type="button"
                onClick={() => setAiProvider(opt.id)}
                className={`px-4 py-2.5 rounded-xl border text-xs sm:text-sm font-semibold transition cursor-pointer ${
                  aiProvider === opt.id
                    ? 'bg-indigo-600 text-white border-indigo-600'
                    : 'surface-subtle text-main hover:border-indigo-400'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          {aiProvider === 'gemini' && (
            <div>
              <label htmlFor="gemini-key" className="block text-xs font-semibold text-muted mb-1">
                Gemini API Key {aiStatus?.gemini_configured ? '(Currently configured — enter new key to replace)' : ''}
              </label>
              <input
                id="gemini-key"
                type="password"
                value={geminiKey}
                onChange={(e) => setGeminiKey(e.target.value)}
                placeholder="AIza..."
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          )}

          {aiProvider === 'openai' && (
            <div>
              <label htmlFor="openai-key" className="block text-xs font-semibold text-muted mb-1">
                OpenAI API Key {aiStatus?.openai_configured ? '(Currently configured — enter new key to replace)' : ''}
              </label>
              <input
                id="openai-key"
                type="password"
                value={openaiKey}
                onChange={(e) => setOpenaiKey(e.target.value)}
                placeholder="sk-..."
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          )}

          {aiProvider === 'ollama' && (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label htmlFor="ollama-url" className="block text-xs font-semibold text-muted mb-1">
                  Ollama Base URL
                </label>
                <input
                  id="ollama-url"
                  type="text"
                  value={ollamaBaseUrl}
                  onChange={(e) => setOllamaBaseUrl(e.target.value)}
                  className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm"
                />
              </div>
              <div>
                <label htmlFor="ollama-model" className="block text-xs font-semibold text-muted mb-1">
                  Ollama Model
                </label>
                <input
                  id="ollama-model"
                  type="text"
                  value={ollamaModel}
                  onChange={(e) => setOllamaModel(e.target.value)}
                  className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm"
                />
              </div>
              <div>
                <label htmlFor="ollama-key" className="block text-xs font-semibold text-muted mb-1">
                  Ollama API Key (for Ollama Cloud)
                </label>
                <input
                  id="ollama-key"
                  type="password"
                  value={ollamaKey}
                  onChange={(e) => setOllamaKey(e.target.value)}
                  placeholder="Optional for localhost"
                  className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm"
                />
              </div>
            </div>
          )}

          <button
            type="submit"
            disabled={savingAi}
            className="px-5 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold transition cursor-pointer"
          >
            {savingAi ? 'Applying AI Settings…' : 'Save & Activate AI Provider'}
          </button>
        </form>
      </div>
    </AppLayout>
  );
}
