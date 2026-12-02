import { AlertCircle, CheckCircle2, Lightbulb } from 'lucide-react';

const CRITERIA = [
  { key: 'technical_accuracy', label: 'Technical Accuracy', weight: '35%', bar: 'bg-indigo-600' },
  { key: 'relevance', label: 'Relevance', weight: '20%', bar: 'bg-emerald-500' },
  { key: 'completeness', label: 'Completeness', weight: '20%', bar: 'bg-sky-500' },
  { key: 'clarity', label: 'Clarity', weight: '15%', bar: 'bg-violet-500' },
  { key: 'communication', label: 'Communication', weight: '10%', bar: 'bg-amber-500' },
];

export default function FeedbackCard({ evaluation }) {
  if (!evaluation) return null;

  const score10 = Number(evaluation.weighted_score_10 ?? 0).toFixed(1);
  const pct = Math.min(100, Math.max(0, Number(evaluation.weighted_score_100 ?? 0)));
  const radius = 44;
  const circumference = 2 * Math.PI * radius;
  const dashOffset = circumference - (pct / 100) * circumference;

  return (
    <div className="surface-card rounded-2xl p-6 space-y-6">
      <div className="flex items-center justify-between gap-4 border-b border-subtle pb-4">
        <div>
          <h3 className="text-lg font-bold text-main">Answer Evaluation</h3>
          <p className="text-xs text-muted">
            Backend-weighted score ({pct}/100) • {evaluation.topic || 'Interview Response'}
          </p>
        </div>
        <span className="px-3 py-1 rounded-full text-xs font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300">
          Weighted Rubric
        </span>
      </div>

      {/* Circular score + 5 criteria bars matching mockup */}
      <div className="grid grid-cols-1 md:grid-cols-12 gap-6 items-center">
        <div className="md:col-span-4 flex flex-col items-center justify-center">
          <div className="relative w-28 h-28 flex items-center justify-center">
            <svg className="w-28 h-28 -rotate-90" viewBox="0 0 100 100">
              <circle
                cx="50"
                cy="50"
                r={radius}
                fill="none"
                stroke="currentColor"
                strokeWidth="8"
                className="text-slate-200 dark:text-slate-800"
              />
              <circle
                cx="50"
                cy="50"
                r={radius}
                fill="none"
                stroke="#10B981"
                strokeWidth="8"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={dashOffset}
              />
            </svg>
            <div className="absolute text-center">
              <span className="text-2xl font-extrabold text-main">{score10}</span>
              <span className="block text-[11px] font-semibold text-muted">/ 10</span>
            </div>
          </div>
        </div>

        <div className="md:col-span-8 space-y-3">
          {CRITERIA.map(({ key, label, weight, bar }) => {
            const val = Number(evaluation.scores?.[key] ?? evaluation[key] ?? 0);
            return (
              <div key={key}>
                <div className="flex justify-between text-xs font-medium mb-1">
                  <span className="text-main">
                    {label} <span className="text-muted">({weight})</span>
                  </span>
                  <span className="font-bold text-main">{val}/10</span>
                </div>
                <div className="h-2 rounded-full bg-slate-200/80 dark:bg-slate-800 overflow-hidden">
                  <div
                    className={`h-full rounded-full ${bar} transition-all duration-500`}
                    style={{ width: `${Math.min(100, val * 10)}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* What you did well / Areas to improve */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="rounded-xl p-4 bg-emerald-500/10 border border-emerald-500/20">
          <p className="text-sm font-bold text-emerald-700 dark:text-emerald-300 flex items-center gap-2 mb-2">
            <CheckCircle2 className="w-4 h-4" /> What You Did Well
          </p>
          <ul className="space-y-1.5 text-xs sm:text-sm text-main">
            {(evaluation.strengths?.length
              ? evaluation.strengths
              : ['Attempted the question clearly.']
            ).map((item, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-emerald-500 font-bold">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>

        <div className="rounded-xl p-4 bg-rose-500/10 border border-rose-500/20">
          <p className="text-sm font-bold text-rose-700 dark:text-rose-300 flex items-center gap-2 mb-2">
            <AlertCircle className="w-4 h-4" /> Areas to Improve
          </p>
          <ul className="space-y-1.5 text-xs sm:text-sm text-main">
            {(evaluation.weaknesses?.length
              ? evaluation.weaknesses
              : ['Add a concrete real-world example to deepen your answer.']
            ).map((item, idx) => (
              <li key={idx} className="flex items-start gap-2">
                <span className="text-rose-500 font-bold">•</span>
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
      </div>

      {evaluation.suggestion && (
        <div className="rounded-xl p-4 bg-amber-500/10 border border-amber-500/25 flex items-start gap-3">
          <Lightbulb className="w-5 h-5 text-amber-500 shrink-0 mt-0.5" />
          <div>
            <p className="text-xs font-bold uppercase tracking-wide text-amber-700 dark:text-amber-300">
              Suggestion
            </p>
            <p className="text-sm text-main mt-0.5">{evaluation.suggestion}</p>
          </div>
        </div>
      )}

      {evaluation.improved_answer && (
        <div className="rounded-xl p-4 surface-subtle">
          <p className="text-xs font-bold uppercase tracking-wide text-indigo-600 dark:text-indigo-300 mb-1">
            Improved Sample Answer
          </p>
          <p className="text-sm text-main leading-relaxed">{evaluation.improved_answer}</p>
        </div>
      )}
    </div>
  );
}
