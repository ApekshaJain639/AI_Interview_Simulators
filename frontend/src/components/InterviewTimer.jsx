import { useEffect } from 'react';
import { Clock } from 'lucide-react';

export function formatDuration(totalSeconds) {
  const secs = Math.max(0, Math.floor(totalSeconds));
  const hrs = Math.floor(secs / 3600);
  const mins = Math.floor((secs % 3600) / 60);
  const rem = secs % 60;
  return [hrs, mins, rem].map((n) => String(n).padStart(2, '0')).join(':');
}

export default function InterviewTimer({ running, seconds, onTick }) {
  useEffect(() => {
    if (!running) return undefined;
    const id = setInterval(() => {
      onTick?.((prev) => prev + 1);
    }, 1000);
    return () => clearInterval(id);
  }, [running, onTick]);

  return (
    <div className="flex items-center gap-2.5 text-emerald-400 font-mono text-lg font-bold tracking-wider">
      <Clock className="w-4 h-4 shrink-0" />
      <span>{formatDuration(seconds)}</span>
    </div>
  );
}
