import { useEffect, useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowRight, CheckCircle2, FileUp, Settings, Sparkles, UploadCloud } from 'lucide-react';
import AppLayout from '../components/AppLayout';
import RobotMascot from '../components/RobotMascot';
import { aiApi, interviewApi } from '../services/api';

const DOMAINS = [
  'Python',
  'Computer Science',
  'Software Development',
  'Web Development',
  'Data Science',
  'Artificial Intelligence',
  'Database Management',
  'Java',
  'System Design',
  'Human Resources',
];

const TYPES = ['Technical', 'HR', 'Coding', 'Mixed'];
const LEVELS = ['Beginner', 'Intermediate', 'Advanced', 'Fresher'];
const DIFFICULTIES = ['Easy', 'Medium', 'Hard'];
const COUNTS = [5, 10, 15, 20];
const PERSONALITIES = ['Professional', 'Friendly', 'Strict', 'HR'];

export default function SetupInterview() {
  const navigate = useNavigate();

  const [config, setConfig] = useState({
    domain: 'Python',
    interview_type: 'Technical',
    experience_level: 'Intermediate',
    difficulty: 'Medium',
    total_questions: 5,
    personality: 'Professional',
    feedback_mode: 'assessment',
    target_company: '',
  });
  const [resumeData, setResumeData] = useState(null);
  const [uploadingResume, setUploadingResume] = useState(false);
  const [starting, setStarting] = useState(false);
  const [error, setError] = useState('');
  const [aiStatus, setAiStatus] = useState(null);

  useEffect(() => {
    aiApi
      .getStatus()
      .then((res) => setAiStatus(res.data))
      .catch(() => {});
  }, []);

  const handleResumeFile = async (file) => {
    if (!file) return;
    setError('');
    if (!file.name.toLowerCase().endsWith('.pdf')) {
      setError('Only PDF resume files (.pdf) are supported.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setError('Resume PDF must be 5 MB or smaller.');
      return;
    }

    setUploadingResume(true);
    try {
      const res = await interviewApi.uploadResume(file);
      setResumeData({ fileName: file.name, ...res.data });
    } catch (err) {
      setError(err.response?.data?.error || 'Could not parse the uploaded PDF resume.');
    } finally {
      setUploadingResume(false);
    }
  };

  const handleStart = async (e) => {
    e.preventDefault();
    setError('');
    setStarting(true);
    try {
      const payload = {
        ...config,
        resume_text: resumeData?.resume_text || '',
        resume_skills: resumeData?.skills || [],
      };
      const res = await interviewApi.start(payload);
      navigate(`/interview/${res.data.interview.id}`, {
        state: { initialSession: res.data },
      });
    } catch (err) {
      setError(
        err.response?.data?.error ||
          'Failed to start interview. Make sure the Flask backend and OpenAI API key are configured.'
      );
    } finally {
      setStarting(false);
    }
  };

  const pillBtn = (active) =>
    `px-3.5 py-2 rounded-xl text-xs sm:text-sm font-semibold border transition cursor-pointer ${
      active
        ? 'bg-indigo-600 text-white border-indigo-600 shadow-sm'
        : 'surface-subtle text-main hover:border-indigo-400'
    }`;

  return (
    <AppLayout
      title="Configure Your Interview"
      subtitle="Select your preferences to start a personalized AI mock interview"
    >
      <div className="surface-card rounded-3xl p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        {/* Left illustration & intelligence summary */}
        <div className="lg:col-span-4 space-y-5">
          <div className="surface-subtle rounded-2xl p-6 text-center flex flex-col items-center">
            <RobotMascot size={160} withLaptop />
            <h2 className="text-lg font-bold text-main mt-3">Adaptive AI Interviewer</h2>
            <p className="text-xs text-muted mt-1 leading-relaxed">
              Questions adapt dynamically to your responses, experience level, and
              uploaded resume skills.
            </p>
          </div>

          <div className="surface-subtle rounded-2xl p-5 space-y-2.5 text-xs text-muted">
            <p className="font-bold text-main flex items-center gap-2 text-sm">
              <Sparkles className="w-4 h-4 text-indigo-500" /> What to Expect
            </p>
            <p>• One question at a time with realistic conversational flow.</p>
            <p>• Contextual follow-up questions if an answer needs depth.</p>
            <p>• Weighted evaluation across 5 rubric dimensions.</p>
          </div>
        </div>

        {/* Right configuration form */}
        <form onSubmit={handleStart} className="lg:col-span-8 space-y-5">
          {aiStatus && (
            <div className="p-3.5 rounded-xl surface-subtle flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="text-main font-medium flex items-center gap-2">
                <Sparkles className="w-4 h-4 text-indigo-500" />
                Active AI Engine:{' '}
                <strong>
                  {aiStatus.ai_provider === 'local_nlp'
                    ? 'Built-in Local Trained NLP (Ready)'
                    : `${aiStatus.ai_provider.toUpperCase()} (${aiStatus.model})`}
                </strong>
              </span>
              <Link
                to="/profile"
                className="inline-flex items-center gap-1 font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                <Settings className="w-3.5 h-3.5" /> Switch / Add Gemini Key
              </Link>
            </div>
          )}

          {error && (
            <div
              role="alert"
              className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-sm"
            >
              {error}
            </div>
          )}

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label htmlFor="setup-domain" className="block text-sm font-semibold text-main mb-1.5">
                Interview Domain
              </label>
              <select
                id="setup-domain"
                value={config.domain}
                onChange={(e) => setConfig((p) => ({ ...p, domain: e.target.value }))}
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {DOMAINS.map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="setup-count" className="block text-sm font-semibold text-main mb-1.5">
                Number of Questions
              </label>
              <select
                id="setup-count"
                value={config.total_questions}
                onChange={(e) =>
                  setConfig((p) => ({ ...p, total_questions: Number(e.target.value) }))
                }
                className="surface-input w-full px-3.5 py-2.5 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {COUNTS.map((c) => (
                  <option key={c} value={c}>
                    {c} Questions
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <span className="block text-sm font-semibold text-main mb-2">Interview Type</span>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              {TYPES.map((t) => (
                <button
                  key={t}
                  type="button"
                  onClick={() => setConfig((p) => ({ ...p, interview_type: t }))}
                  className={pillBtn(config.interview_type === t)}
                >
                  {t}
                </button>
              ))}
            </div>
          </div>

          <div>
            <span className="block text-sm font-semibold text-main mb-2">Experience Level</span>
            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              {LEVELS.map((lvl) => (
                <button
                  key={lvl}
                  type="button"
                  onClick={() => setConfig((p) => ({ ...p, experience_level: lvl }))}
                  className={pillBtn(config.experience_level === lvl)}
                >
                  {lvl}
                </button>
              ))}
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <span className="block text-sm font-semibold text-main mb-2">Difficulty Level</span>
              <div className="grid grid-cols-3 gap-2">
                {DIFFICULTIES.map((diff) => (
                  <button
                    key={diff}
                    type="button"
                    onClick={() => setConfig((p) => ({ ...p, difficulty: diff }))}
                    className={pillBtn(config.difficulty === diff)}
                  >
                    {diff}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label htmlFor="setup-personality" className="block text-sm font-semibold text-main mb-2">
                Interviewer Style
              </label>
              <select
                id="setup-personality"
                value={config.personality}
                onChange={(e) => setConfig((p) => ({ ...p, personality: e.target.value }))}
                className="surface-input w-full px-3.5 py-2 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              >
                {PERSONALITIES.map((p) => (
                  <option key={p} value={p}>
                    {p} Interviewer
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <span className="block text-sm font-semibold text-main mb-1.5">Feedback Mode</span>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setConfig((p) => ({ ...p, feedback_mode: 'assessment' }))}
                  className={pillBtn(config.feedback_mode === 'assessment')}
                >
                  Assessment
                </button>
                <button
                  type="button"
                  onClick={() => setConfig((p) => ({ ...p, feedback_mode: 'practice' }))}
                  className={pillBtn(config.feedback_mode === 'practice')}
                >
                  Instant Practice
                </button>
              </div>
            </div>

            <div>
              <label htmlFor="setup-company" className="block text-sm font-semibold text-main mb-1.5">
                Target Company Style (Optional)
              </label>
              <input
                id="setup-company"
                type="text"
                maxLength={60}
                value={config.target_company}
                onChange={(e) => setConfig((p) => ({ ...p, target_company: e.target.value }))}
                placeholder="e.g. Google, Microsoft, Infosys"
                className="surface-input w-full px-3.5 py-2 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
              />
            </div>
          </div>

          {/* Optional Resume PDF Dropzone */}
          <div>
            <span className="block text-sm font-semibold text-main mb-1.5">
              Upload Resume (Optional PDF)
            </span>
            <label
              htmlFor="resume-upload"
              className="flex flex-col items-center justify-center rounded-2xl border-2 border-dashed border-subtle surface-subtle p-5 text-center cursor-pointer hover:border-indigo-500 transition"
            >
              {uploadingResume ? (
                <p className="text-sm font-medium text-indigo-600 dark:text-indigo-300">
                  Extracting skills from PDF…
                </p>
              ) : resumeData ? (
                <div className="space-y-2">
                  <p className="text-sm font-semibold text-emerald-600 dark:text-emerald-400 flex items-center justify-center gap-2">
                    <CheckCircle2 className="w-4 h-4" /> {resumeData.fileName} parsed
                  </p>
                  {resumeData.skills?.length > 0 && (
                    <div className="flex flex-wrap justify-center gap-1.5">
                      {resumeData.skills.slice(0, 8).map((s) => (
                        <span
                          key={s}
                          className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-indigo-500/12 text-indigo-600 dark:text-indigo-300"
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                  )}
                </div>
              ) : (
                <>
                  <UploadCloud className="w-7 h-7 text-indigo-500 mb-1.5" />
                  <p className="text-sm font-medium text-main flex items-center gap-1.5">
                    <FileUp className="w-4 h-4" /> Click to upload resume PDF (up to 5 MB)
                  </p>
                  <p className="text-xs text-muted mt-0.5">
                    The AI will ask tailored questions about your projects and skills
                  </p>
                </>
              )}
              <input
                id="resume-upload"
                type="file"
                accept=".pdf,application/pdf"
                className="sr-only"
                onChange={(e) => handleResumeFile(e.target.files?.[0])}
              />
            </label>
          </div>

          <button
            type="submit"
            disabled={starting || uploadingResume}
            className="w-full py-3.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 disabled:opacity-60 text-white font-semibold text-sm flex items-center justify-center gap-2 shadow-lg shadow-indigo-600/25 transition cursor-pointer"
          >
            {starting ? (
              'Generating Question 1 with AI…'
            ) : (
              <>
                Start Interview <ArrowRight className="w-4 h-4" />
              </>
            )}
          </button>
        </form>
      </div>
    </AppLayout>
  );
}
