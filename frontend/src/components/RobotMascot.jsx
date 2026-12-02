export default function RobotMascot({ size = 44, withLaptop = false, className = '' }) {
  if (withLaptop) {
    return (
      <svg
        viewBox="0 0 260 240"
        width={size}
        height={size}
        className={className}
        aria-hidden="true"
      >
        <defs>
          <linearGradient id="botGrad" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stopColor="#818CF8" />
            <stop offset="100%" stopColor="#4F46E5" />
          </linearGradient>
          <linearGradient id="bodyGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#FFFFFF" />
            <stop offset="100%" stopColor="#E2E8F0" />
          </linearGradient>
        </defs>
        {/* Soft background glow */}
        <circle cx="130" cy="128" r="96" fill="url(#botGrad)" opacity="0.14" />
        {/* Graduation Cap */}
        <polygon points="130,18 188,42 130,66 72,42" fill="#1E1B4B" />
        <rect x="96" y="48" width="68" height="20" rx="6" fill="#312E81" />
        <line x1="176" y1="45" x2="176" y2="78" stroke="#FBBF24" strokeWidth="3.5" strokeLinecap="round" />
        <circle cx="176" cy="81" r="5" fill="#FBBF24" />
        {/* Robot Head */}
        <rect x="70" y="64" width="120" height="86" rx="34" fill="url(#bodyGrad)" stroke="#CBD5E1" strokeWidth="2" />
        {/* Side Ears */}
        <rect x="54" y="92" width="16" height="32" rx="8" fill="#6366F1" />
        <rect x="190" y="92" width="16" height="32" rx="8" fill="#6366F1" />
        {/* Visor */}
        <rect x="84" y="80" width="92" height="52" rx="18" fill="#0F172A" />
        {/* Glowing Eyes & Smile */}
        <circle cx="110" cy="103" r="8" fill="#38BDF8" />
        <circle cx="150" cy="103" r="8" fill="#38BDF8" />
        <path d="M118 117 Q130 126 142 117" stroke="#38BDF8" strokeWidth="3.5" fill="none" strokeLinecap="round" />
        {/* Torso & Arms */}
        <rect x="86" y="152" width="88" height="52" rx="22" fill="url(#bodyGrad)" stroke="#CBD5E1" strokeWidth="2" />
        <circle cx="130" cy="176" r="10" fill="#6366F1" opacity="0.2" />
        {/* Laptop */}
        <rect x="74" y="168" width="112" height="56" rx="10" fill="#1E293B" stroke="#475569" strokeWidth="2" />
        <rect x="82" y="176" width="96" height="40" rx="5" fill="#312E81" />
        <circle cx="130" cy="196" r="8" fill="#818CF8" opacity="0.85" />
        <rect x="58" y="220" width="144" height="10" rx="5" fill="#475569" />
      </svg>
    );
  }

  return (
    <svg
      viewBox="0 0 64 64"
      width={size}
      height={size}
      className={className}
      aria-hidden="true"
    >
      <defs>
        <linearGradient id="miniBot" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stopColor="#6366F1" />
          <stop offset="100%" stopColor="#4338CA" />
        </linearGradient>
      </defs>
      <circle cx="32" cy="32" r="30" fill="url(#miniBot)" />
      <polygon points="32,8 50,15 32,22 14,15" fill="#1E1B4B" />
      <rect x="16" y="21" width="32" height="25" rx="10" fill="#FFFFFF" />
      <rect x="20" y="26" width="24" height="15" rx="6" fill="#0F172A" />
      <circle cx="27" cy="33" r="2.6" fill="#38BDF8" />
      <circle cx="37" cy="33" r="2.6" fill="#38BDF8" />
      <path d="M28 37 Q32 40 36 37" stroke="#38BDF8" strokeWidth="1.8" fill="none" strokeLinecap="round" />
    </svg>
  );
}
