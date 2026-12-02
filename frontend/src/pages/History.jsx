import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { Trash2 } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import AppLayout from '../components/AppLayout';
import ConfirmDialog from '../components/ConfirmDialog';
import { interviewApi } from '../services/api';

export default function History() {
  const [interviews, setInterviews] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [deleteTargetId, setDeleteTargetId] = useState(null);

  const loadHistory = () => {
    setLoading(true);
    interviewApi
      .history()
      .then((res) => setInterviews(res.data.interviews || []))
      .catch((err) => setError(err.response?.data?.error || 'Could not load interview history.'))
      .finally(() => setLoading(false));
  };

  useEffect(() => {
    loadHistory();
  }, []);

  const handleConfirmDelete = async () => {
    if (!deleteTargetId) return;
    try {
      await interviewApi.remove(deleteTargetId);
      setInterviews((prev) => prev.filter((item) => item.id !== deleteTargetId));
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to delete interview session.');
    } finally {
      setDeleteTargetId(null);
    }
  };

  const completed = interviews
    .filter((i) => i.status === 'completed' && i.overall_score !== null)
    .slice(0, 8)
    .reverse()
    .map((i) => ({
      date: (i.completed_at || i.started_at || '').slice(5, 10),
      score: i.overall_score,
      domain: i.domain,
    }));

  const formatMins = (secs) => {
    if (!secs) return '—';
    const mins = Math.max(1, Math.round(secs / 60));
    return `${mins} mins`;
  };

  return (
    <AppLayout
      title="Interview History"
      subtitle="Track your progress and review past mock interviews"
    >
      {error && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-sm">
          {error}
        </div>
      )}

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-6 items-start">
        {/* Responsive Table */}
        <div className="xl:col-span-8 surface-card rounded-2xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 id="history-table-title" className="text-base font-bold text-main">
              Past Sessions
            </h2>
            <Link
              to="/setup"
              className="px-3.5 py-2 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white text-xs font-semibold transition"
            >
              + New Interview
            </Link>
          </div>

          {loading ? (
            <div className="h-48 rounded-xl surface-subtle animate-pulse" />
          ) : interviews.length === 0 ? (
            <p className="text-sm text-muted py-6">
              You haven&apos;t taken any mock interviews yet.
            </p>
          ) : (
            <div
              tabIndex={0}
              role="region"
              aria-labelledby="history-table-title"
              className="table-wrapper"
            >
              <table className="responsive-table text-sm">
                <thead>
                  <tr className="border-b border-subtle text-left text-xs uppercase tracking-wider text-muted bg-[var(--bg-card)]">
                    <th className="py-3 pr-4">Date</th>
                    <th className="py-3 pr-4">Domain</th>
                    <th className="py-3 pr-4">Type</th>
                    <th className="py-3 pr-4">Difficulty</th>
                    <th className="py-3 pr-4">Score</th>
                    <th className="py-3 pr-4">Duration</th>
                    <th className="py-3 text-right">Action</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-[var(--border-subtle)]">
                  {interviews.map((item) => (
                    <tr key={item.id}>
                      <th scope="row" data-label="Date" className="py-3.5 pr-4 font-medium text-main">
                        {(item.started_at || '').slice(0, 10)}
                      </th>
                      <td data-label="Domain" className="py-3.5 pr-4 font-semibold text-main">
                        {item.domain}
                      </td>
                      <td data-label="Type" className="py-3.5 pr-4 text-muted">
                        {item.interview_type}
                      </td>
                      <td data-label="Difficulty" className="py-3.5 pr-4 text-muted">
                        {item.difficulty}
                      </td>
                      <td data-label="Score" className="py-3.5 pr-4">
                        {item.status === 'completed' ? (
                          <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
                            {item.overall_score ?? 0}%
                          </span>
                        ) : (
                          <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-amber-500/15 text-amber-700 dark:text-amber-300">
                            In Progress
                          </span>
                        )}
                      </td>
                      <td data-label="Duration" className="py-3.5 pr-4 text-muted">
                        {formatMins(item.duration_seconds)}
                      </td>
                      <td data-label="Action" className="py-3.5 text-right">
                        <div className="inline-flex items-center gap-2">
                          <Link
                            to={
                              item.status === 'completed'
                                ? `/report/${item.id}`
                                : `/interview/${item.id}`
                            }
                            className="px-3 py-1.5 rounded-lg surface-subtle text-xs font-semibold text-indigo-600 dark:text-indigo-300 hover:opacity-90"
                          >
                            {item.status === 'completed' ? 'View Report' : 'Resume'}
                          </Link>
                          <button
                            type="button"
                            onClick={() => setDeleteTargetId(item.id)}
                            aria-label="Delete interview"
                            className="p-1.5 rounded-lg text-muted hover:text-rose-500 hover:bg-rose-500/10 transition cursor-pointer"
                          >
                            <Trash2 className="w-4 h-4" />
                          </button>
                        </div>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        {/* Right Progress BarChart */}
        <div className="xl:col-span-4 surface-card rounded-2xl p-6">
          <h2 className="text-base font-bold text-main">Your Progress</h2>
          <p className="text-xs text-muted mb-4">Recent completed interview scores</p>
          {completed.length > 0 ? (
            <div className="h-64">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={completed}>
                  <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                  <XAxis dataKey="date" tick={{ fontSize: 12 }} />
                  <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                  <Tooltip />
                  <Bar dataKey="score" fill="#6366F1" radius={[8, 8, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          ) : (
            <div className="h-52 rounded-xl surface-subtle flex items-center justify-center text-xs text-muted text-center p-4">
              Complete interviews to visualize your score progression bar chart.
            </div>
          )}
        </div>
      </div>

      <ConfirmDialog
        open={Boolean(deleteTargetId)}
        title="Delete interview session?"
        description="This permanently removes the interview transcript, answer evaluations, and performance report."
        confirmLabel="Delete"
        cancelLabel="Cancel"
        variant="danger"
        onConfirm={handleConfirmDelete}
        onCancel={() => setDeleteTargetId(null)}
      />
    </AppLayout>
  );
}
