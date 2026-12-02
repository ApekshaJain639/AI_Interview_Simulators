export default function DashboardCard({ title, value, icon: Icon, tone = 'indigo' }) {
  const tones = {
    indigo:
      'bg-indigo-50/90 dark:bg-indigo-950/40 border-indigo-100 dark:border-indigo-900/50 text-indigo-600 dark:text-indigo-300',
    emerald:
      'bg-emerald-50/90 dark:bg-emerald-950/40 border-emerald-100 dark:border-emerald-900/50 text-emerald-600 dark:text-emerald-300',
    amber:
      'bg-amber-50/90 dark:bg-amber-950/40 border-amber-100 dark:border-amber-900/50 text-amber-600 dark:text-amber-300',
    sky: 'bg-sky-50/90 dark:bg-sky-950/40 border-sky-100 dark:border-sky-900/50 text-sky-600 dark:text-sky-300',
  };

  const badgeClass = tones[tone] || tones.indigo;

  return (
    <div className={`rounded-2xl border p-5 transition hover:-translate-y-0.5 ${badgeClass}`}>
      <div className="flex items-center justify-between gap-3">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wide opacity-80">{title}</p>
          <p className="mt-2 text-3xl font-extrabold text-main">{value}</p>
        </div>
        {Icon && (
          <div className="w-11 h-11 rounded-xl bg-white/75 dark:bg-slate-900/60 flex items-center justify-center shadow-xs">
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>
    </div>
  );
}
