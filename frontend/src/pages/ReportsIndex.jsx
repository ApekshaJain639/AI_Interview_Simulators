import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { FileBarChart2 } from 'lucide-react';
import AppLayout from '../components/AppLayout';
import { interviewApi } from '../services/api';

export default function ReportsIndex() {
  const [completed, setCompleted] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    interviewApi
      .history()
      .then((res) => {
        setCompleted((res.data.interviews || []).filter((i) => i.status === 'completed'));
      })
      .finally(() => setLoading(false));
  }, []);

  return (
    <AppLayout
      title="Performance Reports"
      subtitle="Select any completed interview to view detailed insights or download its PDF"
    >
      {loading ? (
        <div className="h-44 rounded-2xl surface-card animate-pulse" />
      ) : completed.length === 0 ? (
        <div className="surface-card rounded-2xl p-10 text-center space-y-3">
          <FileBarChart2 className="w-10 h-10 text-indigo-500 mx-auto" />
          <h2 className="text-lg font-bold text-main">No Reports Generated Yet</h2>
          <p className="text-sm text-muted max-w-md mx-auto">
            Complete a mock interview to receive your overall score, skill radar chart, and
            personalized improvement plan.
          </p>
          <Link
            to="/setup"
            className="inline-block px-5 py-2.5 rounded-xl bg-indigo-600 text-white text-sm font-semibold hover:bg-indigo-700"
          >
            Start an Interview
          </Link>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {completed.map((item) => (
            <div key={item.id} className="surface-card rounded-2xl p-6 space-y-4">
              <div className="flex items-start justify-between gap-2">
                <div>
                  <p className="text-base font-bold text-main">{item.domain}</p>
                  <p className="text-xs text-muted">
                    {item.interview_type} • {item.difficulty}
                  </p>
                </div>
                <span className="px-3 py-1 rounded-full text-xs font-extrabold bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
                  {item.overall_score ?? 0}/100
                </span>
              </div>
              <p className="text-xs text-muted">
                Completed on {(item.completed_at || item.started_at || '').slice(0, 10)}
              </p>
              <Link
                to={`/report/${item.id}`}
                className="block w-full py-2.5 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-center text-xs font-semibold transition"
              >
                Open Performance Report
              </Link>
            </div>
          ))}
        </div>
      )}
    </AppLayout>
  );
}
