import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  Award,
  BookOpen,
  Clock,
  ClipboardCheck,
  TrendingUp,
} from 'lucide-react';
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import AppLayout from '../components/AppLayout';
import DashboardCard from '../components/DashboardCard';
import { useAuth } from '../context/AuthContext';
import { dashboardApi } from '../services/api';

export default function Dashboard() {
  const { user } = useAuth();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    dashboardApi
      .getDashboard()
      .then((res) => setData(res.data))
      .catch((err) => setError(err.response?.data?.error || 'Failed to load dashboard.'))
      .finally(() => setLoading(false));
  }, []);

  const firstName = (user?.name || 'Student').split(' ')[0];
  const stats = data?.stats || {
    total_interviews: 0,
    average_score: 0,
    best_score: 0,
    practice_hours: 0,
  };

  return (
    <AppLayout
      title={`Hello, ${firstName}!`}
      subtitle="Keep practicing, you're doing great!"
    >
      {error && (
        <div className="mb-6 p-4 rounded-xl bg-rose-500/10 border border-rose-500/25 text-rose-600 dark:text-rose-300 text-sm">
          {error}
        </div>
      )}

      {loading ? (
        <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
          {[1, 2, 3, 4].map((i) => (
            <div key={i} className="h-28 rounded-2xl surface-card animate-pulse" />
          ))}
        </div>
      ) : (
        <div className="space-y-6">
          {/* 4 Pastel KPI Cards matching mockup */}
          <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-5">
            <DashboardCard
              title="Total Interviews"
              value={stats.total_interviews}
              icon={ClipboardCheck}
              tone="indigo"
            />
            <DashboardCard
              title="Average Score"
              value={`${stats.average_score}%`}
              icon={TrendingUp}
              tone="emerald"
            />
            <DashboardCard
              title="Best Score"
              value={`${stats.best_score}%`}
              icon={Award}
              tone="amber"
            />
            <DashboardCard
              title="Practice Time"
              value={`${stats.practice_hours} hrs`}
              icon={Clock}
              tone="sky"
            />
          </div>

          {/* Performance Chart + Recommended Topics */}
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
            <div className="lg:col-span-8 surface-card rounded-2xl p-6">
              <div className="flex items-center justify-between mb-4">
                <div>
                  <h2 className="text-base font-bold text-main">Your Performance</h2>
                  <p className="text-xs text-muted">Score progression across completed interviews</p>
                </div>
                <Link
                  to="/setup"
                  className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
                >
                  New Session →
                </Link>
              </div>

              {data?.performance_trend?.length > 0 ? (
                <div className="h-64 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <LineChart data={data.performance_trend}>
                      <CartesianGrid strokeDasharray="3 3" strokeOpacity={0.2} />
                      <XAxis dataKey="label" tick={{ fontSize: 12 }} />
                      <YAxis domain={[0, 100]} tick={{ fontSize: 12 }} />
                      <Tooltip />
                      <Line
                        type="monotone"
                        dataKey="score"
                        stroke="#5B50EC"
                        strokeWidth={3}
                        dot={{ r: 5, fill: '#5B50EC' }}
                        activeDot={{ r: 7 }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                </div>
              ) : (
                <div className="h-64 rounded-xl surface-subtle flex flex-col items-center justify-center text-center p-6">
                  <TrendingUp className="w-8 h-8 text-indigo-500 mb-2" />
                  <p className="text-sm font-semibold text-main">No completed interviews yet</p>
                  <p className="text-xs text-muted mt-1 max-w-xs">
                    Complete your first mock interview to unlock score trends and readiness analytics.
                  </p>
                </div>
              )}
            </div>

            <div className="lg:col-span-4 surface-card rounded-2xl p-6 flex flex-col justify-between gap-5">
              <div>
                <h2 className="text-base font-bold text-main">Recommended Topics</h2>
                <p className="text-xs text-muted mt-0.5">
                  Personalized from your recent answer evaluations
                </p>

                <ul className="mt-4 space-y-2.5">
                  {(data?.recommended_topics || []).map((topic) => (
                    <li
                      key={topic}
                      className="flex items-center gap-2.5 px-3.5 py-2.5 rounded-xl surface-subtle text-sm font-medium text-main"
                    >
                      <BookOpen className="w-4 h-4 text-indigo-600 dark:text-indigo-400 shrink-0" />
                      <span className="truncate">{topic}</span>
                    </li>
                  ))}
                </ul>
              </div>

              <Link
                to="/setup"
                className="w-full py-3 rounded-xl bg-indigo-600 hover:bg-indigo-700 text-white font-semibold text-sm flex items-center justify-center gap-2 shadow-md shadow-indigo-600/20 transition"
              >
                Start Interview <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>

          {/* Recent Interviews */}
          <div className="surface-card rounded-2xl p-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-base font-bold text-main">Recent Interviews</h2>
              <Link
                to="/history"
                className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 hover:underline"
              >
                View All →
              </Link>
            </div>

            {data?.recent_interviews?.length > 0 ? (
              <div className="divide-y divide-[var(--border-subtle)]">
                {data.recent_interviews.map((item) => (
                  <div
                    key={item.id}
                    className="py-3.5 flex flex-wrap items-center justify-between gap-4"
                  >
                    <div>
                      <p className="text-sm font-bold text-main">
                        {item.domain} — {item.interview_type} • {item.difficulty}
                      </p>
                      <p className="text-xs text-muted mt-0.5">
                        {(item.started_at || '').slice(0, 10)} • {item.experience_level}
                      </p>
                    </div>

                    <div className="flex items-center gap-3">
                      {item.status === 'completed' ? (
                        <>
                          <span className="px-3 py-1 rounded-full text-xs font-bold bg-emerald-500/15 text-emerald-700 dark:text-emerald-300">
                            {item.overall_score ?? 0}%
                          </span>
                          <Link
                            to={`/report/${item.id}`}
                            className="px-3.5 py-1.5 rounded-xl surface-subtle text-xs font-semibold text-indigo-600 dark:text-indigo-300 hover:opacity-90 transition"
                          >
                            View Report
                          </Link>
                        </>
                      ) : (
                        <Link
                          to={`/interview/${item.id}`}
                          className="px-3.5 py-1.5 rounded-xl bg-indigo-600 text-white text-xs font-semibold hover:bg-indigo-700 transition"
                        >
                          Resume
                        </Link>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-sm text-muted py-4">
                No interview sessions found yet. Click <strong>Start Interview</strong> to begin!
              </p>
            )}
          </div>
        </div>
      )}
    </AppLayout>
  );
}
