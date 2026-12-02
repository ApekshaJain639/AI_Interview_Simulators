import RobotMascot from './RobotMascot';

export default function ChatMessage({
  sender,
  text,
  intro,
  topic,
  isFollowUp,
  skipped,
  initials = 'ST',
}) {
  const isAI = sender === 'ai';

  if (isAI) {
    return (
      <div className="flex items-start gap-3 max-w-3xl">
        <div className="shrink-0 mt-0.5">
          <RobotMascot size={36} />
        </div>
        <div className="surface-card rounded-2xl rounded-tl-sm px-4 py-3.5 text-sm leading-relaxed space-y-1.5">
          {(topic || isFollowUp) && (
            <div className="flex flex-wrap items-center gap-2 mb-1">
              {isFollowUp && (
                <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-amber-500/15 text-amber-600 dark:text-amber-300">
                  Contextual Follow-up
                </span>
              )}
              {topic && (
                <span className="px-2 py-0.5 rounded-full text-[11px] font-semibold bg-indigo-500/12 text-indigo-600 dark:text-indigo-300">
                  {topic}
                </span>
              )}
            </div>
          )}
          {intro && <p className="text-muted text-xs sm:text-sm">{intro}</p>}
          <p className="text-main font-medium whitespace-pre-wrap">{text}</p>
        </div>
      </div>
    );
  }

  return (
    <div className="flex items-start justify-end gap-3 ml-auto max-w-3xl">
      <div
        className={`rounded-2xl rounded-tr-sm px-4 py-3 text-sm leading-relaxed ${
          skipped
            ? 'surface-subtle text-muted italic'
            : 'bg-indigo-600 text-white shadow-sm'
        }`}
      >
        <p className="whitespace-pre-wrap">{skipped ? '[Question skipped]' : text}</p>
      </div>
      <div className="w-9 h-9 rounded-full bg-indigo-100 dark:bg-indigo-900/60 text-indigo-700 dark:text-indigo-200 font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
        {initials}
      </div>
    </div>
  );
}
