import { useEffect, useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import {
  AlertCircle,
  CheckCircle2,
  Download,
  FileJson,
  Sparkles,
} from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  PolarAngleAxis,
  PolarGrid,
  PolarRadiusAxis,
  Radar,
  RadarChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import AppLayout from '../components/AppLayout';
import { interviewApi } from '../services/api';

export default function Report() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [downloading, setDownloading] = useState(false);
  const [explanations, setExplanations] = useState({});
  const [explainingId, setExplainingId] = useState(null);

  useEffect(() => {
    interviewApi
      .getReport(id)
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.error || 'Could not load performance report.'))
      .finally(() => setLoading(false));
  }, [id]);

  const handleDownloadPdf = async () => {
    setDownloading(true);
    try {
      const res = await interviewApi.downloadReportPdf(id);
      const url = window.URL.createObjectURL(new Blob([res.data], { type: 'application/pdf' }));
      const a = document.createElement('a');
      a.href = url;
      a.download = `interview-report-${id}.pdf`;
      document.body.appendChild(a);
      a.click();
      a.remove();
      window.URL.revokeObjectURL(url);
    } catch {
      setError('Failed to download PDF report.');
    } finally {
      setDownloading(false);
    }
  };

  const handleDownloadJson = () => {
    if (!data) return;
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `interview-report-${id}.json`;
    document.body.appendChild(a);
    a.click();
    a.remove();
    window.URL.revokeObjectURL(url);
  };

  const handleExplainMistake = async (responseId) => {
    if (explanations[responseId]) return;
    setExplainingId(responseId);
    try {
      const res = await interviewApi.explainMistake(id, responseId);
      setExplanations((prev) => ({ ...prev, [responseId]: res.data.explanation }));
    } catch (err) {
      setError(err.response?.data?.error || 'Unable to generate explanation.');
    } finally {
      setExplainingId(null);
    }
  };

  if (loading) {
    return (
      <AppLayout title="Your Performance Report" subtitle="Analyzing interview results…">
        <div className="h-72 rounded-3xl surface-card animate-pulse" />
      </AppLayout>
    );
  }

  const report = data?.report;
  const interview = data?.interview;
  const comparisons = data?.qa_comparisons || [];
  const overall = Number(report?.overall_score ?? 0);

  const cat = report?.category_scores || {};
  const chartData = [
    { category: 'Technical', score: cat.technical_knowledge ?? 0 },
    { category: 'Relevance', score: cat.answer_relevance ?? 0 },
    { category: 'Problem Solving', score: cat.problem_solving ?? 0 },
    { category: 'Clarity', score: cat.clarity ?? 0 },
    { category: 'Communication', score: cat.communication ?? 0 },
  ];

  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (Math.min(100, overall) / 100) * circumference;

  return (
    <AppLayout
      title="Your Performance Report"
      subtitle={`${interview?.domain || ''} • ${interview?.interview_type || ''} • ${interview?.difficulty || ''}`}
    >
      {error && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-sm">
          {error}
        </div>
      )}

      {report && (
        <div className="space-y-6">
          {/* Top Overview & Actions */}
          <div className="surface-card rounded-3xl p-6 sm:p-8 flex flex-col lg:flex-row items-center justify-between gap-6">
            <div className="flex flex-col sm:flex-row items-center gap-6">
              <div className="relative w-32 h-32 flex items-center justify-center shrink-0">
                <svg className="w-32 h-32 -rotate-90" viewBox="0 0 120 120">
                  <circle
                    cx="60"
                    cy="60"
                    r={radius}
                    fill="none"
                    stroke="currentColor"
                    strokeWidth="10"
                    className="text-slate-200 dark:text-slate-800"
                  />
                  <circle
                    cx="60"
                    cy="60"
                    r={radius}
                    fill="none"
                    stroke="#5B50EC"
                    strokeWidth="10"
                    strokeLinecap="round"
                    strokeDasharray={circumference}
                    strokeDashoffset={dashOffset}
                  />
                </svg>
                <div className="absolute text-center">
                  <span className="text-3xl font-extrabold text-main">{overall}</span>
                  <span className="block text-xs font-semibold text-muted">/ 100</span>
                </div>
              </div>

              <div className="space-y-2 text-center sm:text-left">
                <span className="inline-block px-3 py-1 rounded-full text-xs font-bold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300">
                  Practice Readiness: {report.readiness_level}
                </span>
                <p className="text-sm text-main leading-relaxed max-w-2xl">
                  {report.executive_summary}
                </p>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-2.5 shrink-0">
              <button
                type="button"
                onClick={handleDownloadPdf}
                disabled={downloading}
                className="px-4 py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-sm font-semibold flex items-center gap-2 shadow-sm transition cursor-pointer"
              >
                <Download className="w-4 h-4" />
                {downloading ? 'Preparing PDF…' : 'Download PDF'}
              </button>
              <button
                type="button"
                onClick={handleDownloadJson}
                className="px-3.5 py-2.5 rounded-xl surface-subtle text-main text-sm font-semibold flex items-center gap-1.5 hover:opacity-90 transition cursor-pointer"
              >
                <FileJson className="w-4 h-4" /> JSON
              </button>
            </div>
          </div>

          {/* Radar & Bar Charts */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="surface-card rounded-2xl p-6">
              <h2 className="text-base font-bold text-main mb-2">Interview Skills Radar</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <RadarChart data={chartData}>
                    <PolarGrid />
                    <PolarAngleAxis dataKey="category" tick={{ fontSize: 12 }} />
                    <PolarRadiusAxis domain={[0, 100]} tick={{ fontSize: 10 }} />
                    <Radar
                      name="Score"
                      dataKey="score"
                      stroke="#5B50EC"
                      fill="#5B50EC"
                      fillOpacity={0.35}
                    />
                    <Tooltip />
                  </RadarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="surface-card rounded-2xl p-6">
              <h2 className="text-base font-bold text-main mb-2">Category-Wise Scores (0–100)</h2>
              <div className="h-64">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                    <XAxis dataKey="category" tick={{ fontSize: 12 }} />
                    <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                    <Tooltip />
                    <Bar dataKey="score" fill="#5B50EC" radius={[8, 8, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          {/* Strengths & Areas of Improvement */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            <div className="surface-card rounded-2xl p-6">
              <h2 className="text-base font-bold text-emerald-700 dark:text-emerald-300 flex items-center gap-2 mb-3">
                <CheckCircle2 className="w-5 h-5" /> Strengths
              </h2>
              <ul className="space-y-2 text-sm text-main">
                {(report.strengths || []).map((s, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-emerald-500 font-bold">✓</span>
                    <span>{s}</span>
                  </li>
                ))}
              </ul>
            </div>

            <div className="surface-card rounded-2xl p-6">
              <h2 className="text-base font-bold text-rose-700 dark:text-rose-300 flex items-center gap-2 mb-3">
                <AlertCircle className="w-5 h-5" /> Areas of Improvement
              </h2>
              <ul className="space-y-2 text-sm text-main">
                {(report.weaknesses || []).map((w, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-rose-500 font-bold">!</span>
                    <span>{w}</span>
                  </li>
                ))}
              </ul>
            </div>
          </div>

          {/* Recommended Study Topics & Improvement Plan */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-5 surface-card rounded-2xl p-6 space-y-3">
              <h2 className="text-base font-bold text-main">Recommended Study Topics</h2>
              <div className="flex flex-wrap gap-2">
                {(report.recommended_topics || []).map((t) => (
                  <span
                    key={t}
                    className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300"
                  >
                    {t}
                  </span>
                ))}
              </div>
            </div>

            <div className="lg:col-span-7 surface-card rounded-2xl p-6 space-y-3">
              <h2 className="text-base font-bold text-main">Personalized Improvement Plan</h2>
              <ol className="space-y-2 text-sm text-main list-decimal list-inside">
                {(report.improvement_plan || []).map((step, idx) => (
                  <li key={idx}>{step}</li>
                ))}
              </ol>
            </div>
          </div>

          {/* Question-by-Question Answer Comparison + Explain My Mistake */}
          <div className="surface-card rounded-2xl p-6 space-y-5">
            <div className="flex items-center justify-between">
              <h2 className="text-base font-bold text-main">
                Answer Comparison & AI Coaching
              </h2>
              <Link
                to="/setup"
                className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                Practice Again →
              </Link>
            </div>

            <div className="space-y-5">
              {comparisons.map((item) => {
                const exp = explanations[item.response_id];
                return (
                  <div
                    key={item.response_id}
                    className="rounded-2xl surface-subtle p-5 space-y-4"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div>
                        <span className="text-xs font-bold text-indigo-600 dark:text-indigo-300">
                          Question {item.question_number}
                          {item.is_follow_up ? ' (Follow-up)' : ''} • {item.topic}
                        </span>
                        <h3 className="text-sm sm:text-base font-bold text-main mt-1">
                          {item.question}
                        </h3>
                      </div>
                      <span className="px-3 py-1 rounded-full text-xs font-bold bg-indigo-500/15 text-indigo-600 dark:text-indigo-300">
                        {item.score_100}/100
                      </span>
                    </div>

                    <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-sm">
                      <div className="rounded-xl p-4 bg-[var(--bg-card)] border border-subtle">
                        <p className="text-xs font-bold uppercase tracking-wide text-muted mb-1.5">
                          Your Answer
                        </p>
                        <p className="text-main leading-relaxed">
                          {item.skipped
                            ? '[Question skipped]'
                            : item.student_answer || 'No response recorded.'}
                        </p>
                      </div>

                      <div className="rounded-xl p-4 bg-[var(--bg-card)] border border-subtle">
                        <p className="text-xs font-bold uppercase tracking-wide text-emerald-600 dark:text-emerald-400 mb-1.5">
                          Improved Sample Answer
                        </p>
                        <p className="text-main leading-relaxed">
                          {item.improved_answer || item.suggestion || 'Review core concepts for this topic.'}
                        </p>
                      </div>
                    </div>

                    <div>
                      <button
                        type="button"
                        onClick={() => handleExplainMistake(item.response_id)}
                        disabled={explainingId === item.response_id}
                        className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300 hover:bg-indigo-500/20 inline-flex items-center gap-1.5 transition cursor-pointer"
                      >
                        <Sparkles className="w-3.5 h-3.5" />
                        {explainingId === item.response_id
                          ? 'Analyzing your answer…'
                          : exp
                            ? 'AI Coaching Breakdown'
                            : 'Explain My Mistake'}
                      </button>

                      {exp && (
                        <div className="mt-3 rounded-xl p-4 bg-[var(--bg-card)] border border-indigo-500/25 grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs sm:text-sm">
                          <div>
                            <p className="font-bold text-emerald-600 dark:text-emerald-400">
                              What Went Well
                            </p>
                            <p className="text-main mt-0.5">{exp.what_went_well}</p>
                          </div>
                          <div>
                            <p className="font-bold text-rose-600 dark:text-rose-400">
                              What Was Incorrect or Missing
                            </p>
                            <p className="text-main mt-0.5">{exp.what_was_incorrect_or_missing}</p>
                          </div>
                          <div>
                            <p className="font-bold text-indigo-600 dark:text-indigo-300">
                              What the Interviewer Expected
                            </p>
                            <p className="text-main mt-0.5">{exp.what_interviewer_expected}</p>
                          </div>
                          <div>
                            <p className="font-bold text-amber-600 dark:text-amber-300">
                              How to Answer Better
                            </p>
                            <p className="text-main mt-0.5">{exp.how_to_answer_better}</p>
                          </div>
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </AppLayout>
  );
}
