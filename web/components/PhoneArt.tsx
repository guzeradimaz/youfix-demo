// Условная иллюстрация телефона (не фото). Блок камер зависит от бренда и "Pro"-версии.
const COLORS: Record<string, string> = {
  Белый: '#e9e6df',
  Синий: '#3b5a8c',
  'Тёмная ночь': '#22262d',
  Графит: '#4a4c50',
  Фиолетовый: '#8f7cb4',
  Золотой: '#d8c39a',
  Титан: '#9b958c',
  Голубой: '#9cc3e0',
  Чёрный: '#1b1c1f',
  'Серый титан': '#7c7f84',
  Зелёный: '#7fa88c',
};

export default function PhoneArt({
  brand,
  model,
  color,
  className = '',
}: {
  brand: string;
  model: string;
  color: string;
  className?: string;
}) {
  const fill = COLORS[color] ?? '#5a5f66';
  const pro = /pro|ultra|max/i.test(model) || brand === 'samsung';
  const light = ['Белый', 'Золотой', 'Голубой', 'Титан'].includes(color);
  const lens = light ? '#2a2c30' : '#0b0c0e';
  const edge = light ? '#bdb8ae' : '#3a3e45';

  return (
    <svg viewBox="-28 8 180 135" className={className} aria-hidden>
      <rect x="-28" y="8" width="180" height="135" fill="var(--raised)" />
      <g transform="rotate(-8 60 80)">
        <rect x="31" y="16" width="62" height="124" rx="13" fill={fill} stroke={edge} strokeWidth="1.5" />
        {brand === 'apple' ? (
          <>
            <rect x="37" y="22" width={pro ? 28 : 24} height={pro ? 28 : 24} rx="7" fill={light ? '#d6d1c7' : '#00000033'} />
            <circle cx="45" cy="30" r="5" fill={lens} />
            <circle cx={pro ? 57 : 45} cy={pro ? 36 : 40} r="5" fill={lens} />
            {pro && <circle cx="45" cy="42" r="5" fill={lens} />}
            <circle cx="62" cy="80" r="6" fill="none" stroke={edge} strokeWidth="1.2" />
          </>
        ) : (
          <>
            <circle cx="43" cy="30" r="5" fill={lens} stroke={edge} />
            <circle cx="43" cy="43" r="5" fill={lens} stroke={edge} />
            {pro && <circle cx="43" cy="56" r="5" fill={lens} stroke={edge} />}
            <circle cx="54" cy="30" r="1.8" fill="#CFE0FF" />
          </>
        )}
      </g>
    </svg>
  );
}
