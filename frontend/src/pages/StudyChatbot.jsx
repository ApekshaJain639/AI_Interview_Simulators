import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import { Lightbulb, Send, Settings, Sparkles } from 'lucide-react';
import AppLayout from '../components/AppLayout';
import RobotMascot from '../components/RobotMascot';
import { useAuth } from '../context/AuthContext';
import { aiApi, assistantApi } from '../services/api';

const DOMAINS = [
  'General',
  'Python',
  'Computer Science',
  'Software Development',
  'Web Development',
  'Database Management',
  'Data Science',
  'Artificial Intelligence',
  'Java',
  'System Design',
  'Human Resources',
];

const QUICK_QUESTIONS = [
  'What is the difference between a list and a tuple in Python?',
  'How does the Global Interpreter Lock (GIL) work in Python?',
  'How do database indexes speed up SQL queries?',
  'Explain the STAR method with an HR teamwork example',
  'How does React reconciliation and key prop work?',
];

export default function StudyChatbot() {
  const { user } = useAuth();
  const [domain, setDomain] = useState('General');
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [error, setError] = useState('');
  const [aiStatus, setAiStatus] = useState(null);
  const [messages, setMessages] = useState([
    {
      id: 'welcome',
      role: 'assistant',
      answer:
        "Hi! I'm your AI Interview Study Chatbot. Ask me any technical, coding, DBMS, system design, or HR interview question—I'll give you a clear answer, key takeaways, an example, and an interview tip.",
      key_points: [],
      example: '',
      interview_tip: '',
      follow_up_suggestions: [],
    },
  ]);

  const bottomRef = useRef(null);

  useEffect(() => {
    aiApi
      .getStatus()
      .then((res) => setAiStatus(res.data))
      .catch(() => {});
  }, []);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const initials = (user?.name || 'ST')
    .split(' ')
    .map((p) => p[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  const sendQuestion = async (questionText) => {
    const trimmed = questionText.trim();
    if (!trimmed || sending) return;

    setError('');
    const userMsg = { id: `u-${Date.now()}`, role: 'user', text: trimmed };
    const nextMessages = [...messages, userMsg];
    setMessages(nextMessages);
    setInput('');
    setSending(true);

    const historyPayload = nextMessages
      .filter((m) => m.id !== 'welcome')
      .slice(-6)
      .map((m) => ({
        role: m.role,
        text: m.role === 'user' ? m.text : m.answer,
      }));

    try {
      const res = await assistantApi.chat({
        message: trimmed,
        domain,
        history: historyPayload,
      });
      setMessages((prev) => [
        ...prev,
        {
          id: `a-${Date.now()}`,
          role: 'assistant',
          ...res.data,
        },
      ]);
    } catch (err) {
      setError(err.response?.data?.error || 'Could not get an answer from the AI Study Chatbot.');
    } finally {
      setSending(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendQuestion(input);
  };

  return (
    <AppLayout
      title="AI Study Chatbot"
      subtitle="Ask any technical, coding, or HR question and get interview-ready answers"
    >
      <div className="space-y-4">
        {/* Top bar: Domain filter & AI engine status */}
        <div className="surface-card rounded-2xl p-4 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <label htmlFor="chatbot-domain" className="text-xs font-semibold text-muted">
              Topic Focus:
            </label>
            <select
              id="chatbot-domain"
              value={domain}
              onChange={(e) => setDomain(e.target.value)}
              className="surface-input px-3 py-1.5 rounded-xl text-xs sm:text-sm font-medium focus:outline-none focus:ring-2 focus:ring-indigo-500"
            >
              {DOMAINS.map((d) => (
                <option key={d} value={d}>
                  {d}
                </option>
              ))}
            </select>
          </div>

          <div className="flex items-center gap-2.5">
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300">
              Engine:{' '}
              {aiStatus?.ai_provider === 'local_nlp'
                ? 'Local Trained NLP'
                : (aiStatus?.ai_provider || 'AI').toUpperCase()}
            </span>
            <Link
              to="/profile"
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl surface-subtle text-xs font-semibold text-main hover:opacity-90"
            >
              <Settings className="w-3.5 h-3.5" /> Configure Gemini / OpenAI Key
            </Link>
          </div>
        </div>

        {/* Quick-start sample questions */}
        <div className="flex flex-wrap gap-2">
          {QUICK_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              disabled={sending}
              onClick={() => sendQuestion(q)}
              className="px-3 py-1.5 rounded-full surface-subtle text-xs font-medium text-main hover:border-indigo-400 border border-subtle transition cursor-pointer"
            >
              {q}
            </button>
          ))}
        </div>

        {/* Chat window */}
        <div className="surface-card rounded-3xl flex flex-col h-[calc(100vh-19rem)] min-h-[420px]">
          <div className="flex-1 overflow-y-auto p-5 sm:p-6 space-y-5">
            {messages.map((msg) =>
              msg.role === 'user' ? (
                <div key={msg.id} className="flex items-start justify-end gap-3 ml-auto max-w-2xl">
                  <div className="rounded-2xl rounded-tr-sm px-4 py-3 bg-indigo-600 text-white text-sm leading-relaxed">
                    {msg.text}
                  </div>
                  <div className="w-8 h-8 rounded-full bg-indigo-100 dark:bg-indigo-900/60 text-indigo-700 dark:text-indigo-200 font-bold text-xs flex items-center justify-center shrink-0">
                    {initials}
                  </div>
                </div>
              ) : (
                <div key={msg.id} className="flex items-start gap-3 max-w-3xl">
                  <div className="shrink-0 mt-0.5">
                    <RobotMascot size={34} />
                  </div>
                  <div className="surface-subtle rounded-2xl rounded-tl-sm p-4 sm:p-5 space-y-3 text-sm">
                    <p className="text-main leading-relaxed whitespace-pre-wrap">{msg.answer}</p>

                    {msg.key_points?.length > 0 && (
                      <ul className="space-y-1 text-xs sm:text-sm text-main">
                        {msg.key_points.map((pt, i) => (
                          <li key={i} className="flex items-start gap-2">
                            <span className="text-indigo-500 font-bold">•</span>
                            <span>{pt}</span>
                          </li>
                        ))}
                      </ul>
                    )}

                    {msg.example && (
                      <div className="rounded-xl p-3 bg-[var(--bg-card)] border border-subtle text-xs sm:text-sm">
                        <p className="font-bold text-indigo-600 dark:text-indigo-300 mb-1">
                          Practical Example
                        </p>
                        <p className="text-main whitespace-pre-wrap">{msg.example}</p>
                      </div>
                    )}

                    {msg.interview_tip && (
                      <div className="rounded-xl p-3 bg-amber-500/10 border border-amber-500/20 flex items-start gap-2 text-xs sm:text-sm">
                        <Lightbulb className="w-4 h-4 text-amber-500 shrink-0 mt-0.5" />
                        <p className="text-main">
                          <strong className="text-amber-700 dark:text-amber-300">
                            Interview Tip:{' '}
                          </strong>
                          {msg.interview_tip}
                        </p>
                      </div>
                    )}

                    {msg.follow_up_suggestions?.length > 0 && (
                      <div className="flex flex-wrap gap-2 pt-1">
                        {msg.follow_up_suggestions.map((s) => (
                          <button
                            key={s}
                            type="button"
                            onClick={() => sendQuestion(s)}
                            className="px-2.5 py-1 rounded-lg bg-indigo-500/10 text-indigo-600 dark:text-indigo-300 text-xs font-medium hover:bg-indigo-500/20 inline-flex items-center gap-1 cursor-pointer"
                          >
                            <Sparkles className="w-3 h-3" /> {s}
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              )
            )}

            {sending && (
              <div className="flex items-center gap-2.5 text-xs text-muted pl-2">
                <span className="w-2.5 h-2.5 rounded-full bg-indigo-500 animate-ping" />
                <span>AI Study Chatbot is preparing your answer…</span>
              </div>
            )}
            <div ref={bottomRef} />
          </div>

          <div className="border-t border-subtle p-4 space-y-2">
            {error && (
              <p role="alert" className="text-xs text-rose-600 dark:text-rose-300">
                {error}
              </p>
            )}
            <form onSubmit={handleSubmit} className="flex items-center gap-2.5">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={sending}
                placeholder="Ask any interview, coding, Python, DBMS, or HR question…"
                className="surface-input flex-1 px-4 py-3 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="px-5 py-3 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-50 text-white text-sm font-semibold flex items-center gap-2 cursor-pointer"
              >
                <Send className="w-4 h-4" /> Ask
              </button>
            </form>
          </div>
        </div>
      </div>
    </AppLayout>
  );
}
