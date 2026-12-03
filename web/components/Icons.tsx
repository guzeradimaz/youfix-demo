// Простые инлайн-иконки, нарисованы для демо (без стоков).
import type { SVGProps } from 'react';

type P = SVGProps<SVGSVGElement> & { size?: number };
const base = (size = 24, rest: SVGProps<SVGSVGElement> = {}) => ({
  width: size,
  height: size,
  viewBox: '0 0 24 24',
  fill: 'none',
  stroke: 'currentColor',
  strokeWidth: 1.8,
  strokeLinecap: 'round' as const,
  strokeLinejoin: 'round' as const,
  'aria-hidden': true,
  ...rest,
});

export const IconPhone = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2" />
  </svg>
);
export const IconTelegram = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M21 4 3 11l6 2.5M21 4l-3 16-6.5-5M21 4 9 13.5m0 0V19l2.5-4" />
  </svg>
);
export const IconViber = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M12 3c5 0 8 2 8 7.5S17 18 12 18l-3 3v-3.4C5.5 16.6 4 14 4 10.5 4 5 7 3 12 3Z" />
    <path d="M10 8.5c0 3 2.5 5.5 5.5 5.5M13 7.5a3 3 0 0 1 3 3" />
  </svg>
);
export const IconPin = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M12 21s7-6.2 7-11.5A7 7 0 0 0 5 9.5C5 14.8 12 21 12 21Z" />
    <circle cx="12" cy="9.5" r="2.5" />
  </svg>
);
export const IconClock = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <circle cx="12" cy="12" r="8.5" />
    <path d="M12 7.5V12l3 2" />
  </svg>
);
export const IconStar = ({ size, ...r }: P) => (
  <svg {...base(size, { ...r, fill: 'currentColor', stroke: 'none' })}>
    <path d="m12 3 2.7 5.6 6.1.8-4.5 4.2 1.1 6.1L12 16.8l-5.4 2.9 1.1-6.1L3.2 9.4l6.1-.8Z" />
  </svg>
);
export const IconSearch = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <circle cx="11" cy="11" r="6.5" />
    <path d="m20 20-4.2-4.2" />
  </svg>
);
export const IconCheck = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="m5 12.5 4.5 4.5L19 7.5" />
  </svg>
);
export const IconArrow = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M5 12h14m-5-5 5 5-5 5" />
  </svg>
);
export const IconBack = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M19 12H5m5-5-5 5 5 5" />
  </svg>
);
export const IconClose = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M6 6l12 12M18 6 6 18" />
  </svg>
);
export const IconEye = ({ size, ...r }: P) => (
  <svg {...base(size, r)}>
    <path d="M2.5 12S6 5.5 12 5.5 21.5 12 21.5 12 18 18.5 12 18.5 2.5 12 2.5 12Z" />
    <circle cx="12" cy="12" r="3" />
  </svg>
);

/* Иконки поломок */
export const FaultIcon = ({ id, size = 28 }: { id: string; size?: number }) => {
  const b = base(size, { viewBox: '0 0 32 32' });
  switch (id) {
    case 'screen':
      return (
        <svg {...b}>
          <rect x="9" y="3" width="14" height="26" rx="3" />
          <path d="m13 9 3 4-2 3 4 4-1 4" />
        </svg>
      );
    case 'battery':
      return (
        <svg {...b}>
          <rect x="10" y="6" width="12" height="22" rx="2.5" />
          <path d="M14 3.5h4M16.5 11 14 17h4l-2.5 6" />
        </svg>
      );
    case 'port':
      return (
        <svg {...b}>
          <rect x="7" y="12" width="18" height="8" rx="4" />
          <path d="M12 16h8M16 20v8M16 4v8" />
        </svg>
      );
    case 'camera':
      return (
        <svg {...b}>
          <rect x="5" y="5" width="22" height="22" rx="6" />
          <circle cx="12" cy="12" r="3.5" />
          <circle cx="12" cy="21" r="3" />
          <circle cx="21" cy="16.5" r="2.5" />
        </svg>
      );
    case 'back':
      return (
        <svg {...b}>
          <rect x="9" y="3" width="14" height="26" rx="3" />
          <rect x="11.5" y="5.5" width="5" height="5" rx="1.5" />
          <path d="m15 15 3 3-2 2 3 4" />
        </svg>
      );
    case 'water':
      return (
        <svg {...b}>
          <path d="M16 4s8 8.5 8 14a8 8 0 0 1-16 0C8 12.5 16 4 16 4Z" />
          <path d="M12 19a4 4 0 0 0 4 4" />
        </svg>
      );
    case 'power':
      return (
        <svg {...b}>
          <path d="M16 5v10" />
          <path d="M10 8.5a9 9 0 1 0 12 0" />
        </svg>
      );
    default:
      return null;
  }
};

/* Иллюстрации вопросов trade-in */
export const QuizIcon = ({ id, size = 56 }: { id: string; size?: number }) => {
  const common = {
    width: size,
    height: size,
    viewBox: '0 0 64 64',
    fill: 'none',
    strokeWidth: 2,
    strokeLinecap: 'round' as const,
    strokeLinejoin: 'round' as const,
    'aria-hidden': true,
  };
  const a = 'var(--accent)';
  const i = 'var(--ink)';
  switch (id) {
    case 'screen':
      return (
        <svg {...common}>
          <rect x="18" y="6" width="28" height="52" rx="6" stroke={i} />
          <rect x="22" y="12" width="20" height="38" rx="2" stroke={a} />
          <path d="M26 20l6 6-3 4 7 8" stroke={a} />
          <path d="M29 9h6" stroke={i} />
        </svg>
      );
    case 'body':
      return (
        <svg {...common}>
          <rect x="18" y="6" width="28" height="52" rx="6" stroke={i} />
          <rect x="22" y="10" width="10" height="10" rx="3" stroke={i} />
          <circle cx="27" cy="15" r="2" stroke={i} />
          <path d="M18 34c-3 0-3 6 0 6M46 44c3 0 3 5 0 5" stroke={a} />
          <path d="M36 40l4 3M38 36l4 2" stroke={a} />
        </svg>
      );
    case 'battery':
      return (
        <svg {...common}>
          <rect x="20" y="12" width="24" height="44" rx="5" stroke={i} />
          <path d="M28 7h8" stroke={i} />
          <rect x="24" y="28" width="16" height="24" rx="2" fill={a} stroke="none" />
          <path d="M24 22h16" stroke={i} strokeDasharray="2 3" />
        </svg>
      );
    case 'biometry':
      return (
        <svg {...common}>
          <path d="M14 22v-6a4 4 0 0 1 4-4h6M40 12h6a4 4 0 0 1 4 4v6M50 42v6a4 4 0 0 1-4 4h-6M24 52h-6a4 4 0 0 1-4-4v-6" stroke={i} />
          <path d="M26 26v3M38 26v3M32 26v8h-2M26 40c3 3 9 3 12 0" stroke={a} />
        </svg>
      );
    case 'kit':
      return (
        <svg {...common}>
          <path d="M10 24l22-10 22 10v24L32 58 10 48Z" stroke={i} />
          <path d="M10 24l22 10 22-10M32 34v24" stroke={i} />
          <path d="M40 40c4 2 6 6 4 10" stroke={a} />
          <rect x="42" y="49" width="5" height="7" rx="1" stroke={a} />
        </svg>
      );
    default:
      return null;
  }
};
