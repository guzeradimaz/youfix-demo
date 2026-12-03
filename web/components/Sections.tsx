import { config } from '@/lib/data';
import { byn, durationLabel, findFault, findModel, repairRange } from '@/lib/pricing';
import { botLink } from '@/lib/api';
import { IconArrow, IconClock, IconEye, IconPhone, IconPin, IconStar, IconTelegram, IconViber } from './Icons';

const mapsSearch = `https://www.google.com/maps/search/?api=1&query=${encodeURIComponent(config.mapsQuery)}`;
const mapsEmbed = `https://maps.google.com/maps?q=${encodeURIComponent(config.mapsQuery)}&z=16&output=embed`;

export function Header({ home = true }: { home?: boolean }) {
  const pre = home ? '' : '../';
  return (
    <header className="sticky top-0 z-40 border-b border-line bg-bg">
      <div className="wrap flex h-[60px] items-center justify-between gap-3">
        <a href={home ? '#top' : '../'} className="flex items-baseline gap-2">
          <span className="text-[20px] font-extrabold tracking-[-0.03em]">
            {config.brand}
            <span className="text-accent">.</span>
          </span>
          <span className="hidden text-[12px] text-muted sm:inline">{config.signName}</span>
        </a>
        <nav className="hidden items-center gap-6 text-[14px] text-muted lg:flex">
          <a href={`${pre}#repair`} className="hover:text-ink">Ремонт</a>
          <a href={`${pre}#tradein`} className="hover:text-ink">Обмен</a>
          <a href={`${pre}#stock`} className="hover:text-ink">Б/у в наличии</a>
          <a href={`${pre}#status`} className="hover:text-ink">Статус</a>
          <a href={`${pre}#contacts`} className="hover:text-ink">Контакты</a>
        </nav>
        <a href={config.phoneHref} className="btn-sm border border-line bg-surface font-mono text-[13px]">
          <IconPhone size={16} className="text-accent" />
          <span className="hidden sm:inline">{config.phone}</span>
          <span className="sm:hidden">Позвонить</span>
        </a>
      </div>
    </header>
  );
}

const EXAMPLES: [string, string][] = [
  ['iphone-13', 'screen'],
  ['iphone-11', 'battery'],
  ['galaxy-s23', 'port'],
];

export function Hero() {
  return (
    <section id="top" className="relative overflow-hidden border-b border-line">
      <div
        className="pointer-events-none absolute inset-0 opacity-[0.07]"
        style={{
          backgroundImage: 'linear-gradient(var(--ink) 1px, transparent 1px), linear-gradient(90deg, var(--ink) 1px, transparent 1px)',
          backgroundSize: '28px 28px',
        }}
      />
      <div className="wrap relative grid gap-8 py-8 md:grid-cols-[1.45fr_1fr] md:items-center md:py-16">
        <div>
          <div className="flex flex-wrap gap-2">
            <span className="inline-flex h-7 items-center gap-1.5 rounded-full bg-accent px-3 text-[12px] font-bold text-accent-ink">
              <IconClock size={14} /> Работаем до {config.closeTime}
            </span>
            <a
              href={mapsSearch}
              target="_blank"
              rel="noopener"
              className="inline-flex h-7 items-center gap-1.5 rounded-full border border-line bg-surface px-3 text-[12px] font-semibold"
            >
              <IconStar size={13} className="text-accent" /> {String(config.rating).replace('.', ',')} · {config.reviews} отзыва в {config.reviewsSource}
            </a>
          </div>
          <h1 className="mt-4 text-[34px] font-extrabold leading-[1.02] tracking-[-0.035em] md:text-[56px]">
            Ремонт смартфонов у вокзала до {config.closeTime}.{' '}
            <span className="text-accent">Цена - сразу на сайте</span>
          </h1>
          <p className="mt-4 flex items-start gap-2 text-[15px] text-muted md:text-[17px]">
            <IconPin size={18} className="mt-0.5 shrink-0 text-accent" />
            {config.address}, {config.landmark}
          </p>
          <div className="mt-6 grid gap-2 sm:flex sm:flex-wrap">
            <a href="#repair" className="btn-primary">
              Рассчитать ремонт <IconArrow size={18} />
            </a>
            <a href="#tradein" className="btn-ghost">
              Сдать телефон в обмен
            </a>
            <a href={botLink('site')} target="_blank" rel="noopener" className="btn-ghost">
              <IconTelegram size={20} className="text-accent" /> Написать в Telegram
            </a>
          </div>
        </div>

        <div className="card p-4 md:p-5">
          <div className="flex items-center justify-between">
            <div className="eyebrow">Примерные цены</div>
            <span className="demo-tag">демо</span>
          </div>
          <ul className="mt-2 divide-y divide-line">
            {EXAMPLES.map(([m, f]) => {
              const model = findModel(m)!;
              const fault = findFault(f)!;
              const r = repairRange(model, f);
              return (
                <li key={m + f} className="flex items-center justify-between gap-3 py-3">
                  <div>
                    <div className="text-[15px] font-semibold">
                      {fault.name} · {model.name}
                    </div>
                    <div className="text-[12px] text-muted">срок {durationLabel(fault)}</div>
                  </div>
                  <div className="whitespace-nowrap font-mono text-[15px] font-bold">от {byn(r[0])}</div>
                </li>
              );
            })}
          </ul>
          <a href="#repair" className="mt-1 inline-flex h-10 items-center gap-1.5 text-[14px] font-semibold text-accent">
            Своя модель <IconArrow size={16} />
          </a>
        </div>
      </div>
    </section>
  );
}

export function Why() {
  const items = [
    { icon: <IconClock size={22} />, title: `До ${config.closeTime}`, text: 'После работы и перед поездом' },
    { icon: <IconPin size={22} />, title: 'У вокзала', text: config.address },
    {
      icon: <IconStar size={22} />,
      title: `${String(config.rating).replace('.', ',')} - ${config.reviews} отзыва`,
      text: `${config.reviewsSource} Карты`,
      href: mapsSearch,
    },
    { icon: <IconEye size={22} />, title: 'Диагностика при вас', text: 'До начала ремонта' },
  ];
  return (
    <section id="why" className="border-y border-line bg-[#0E1118]">
      <div className="wrap py-12 md:py-16">
        <div className="eyebrow">Почему мы</div>
        <h2 className="h2 mt-2">{config.signName}</h2>
        <div className="mt-5 grid grid-cols-2 gap-2.5 md:grid-cols-4 md:gap-4">
          {items.map((i) => {
            const body = (
              <>
                <span className="grid h-10 w-10 place-items-center rounded-[12px] bg-accent text-accent-ink">{i.icon}</span>
                <div className="mt-3 text-[16px] font-bold leading-tight">{i.title}</div>
                <div className="mt-1 text-[13px] leading-snug text-muted">{i.text}</div>
                {i.href && <div className="mt-2 text-[13px] font-semibold text-accent">Отзывы</div>}
              </>
            );
            return i.href ? (
              <a key={i.title} href={i.href} target="_blank" rel="noopener" className="card block p-3.5 hover:border-accent md:p-5">
                {body}
              </a>
            ) : (
              <div key={i.title} className="card p-3.5 md:p-5">
                {body}
              </div>
            );
          })}
        </div>
      </div>
    </section>
  );
}

export function Contacts() {
  return (
    <section id="contacts" className="border-t border-line">
      <div className="wrap grid gap-4 py-12 md:grid-cols-[1fr_1.3fr] md:py-16">
        <div>
          <div className="eyebrow">Контакты</div>
          <h2 className="h2 mt-2">Адрес</h2>
          <dl className="mt-5 space-y-3 text-[15px]">
            <div className="flex gap-3">
              <IconPin size={20} className="mt-0.5 shrink-0 text-accent" />
              <div>
                <dt className="font-semibold">
                  {config.city}, {config.address}
                </dt>
                <dd className="text-muted">{config.landmark}</dd>
              </div>
            </div>
            <div className="flex gap-3">
              <IconClock size={20} className="mt-0.5 shrink-0 text-accent" />
              <div>
                <dt className="font-semibold">Работаем {config.hours}</dt>
              </div>
            </div>
          </dl>
          <div className="mt-5 grid gap-2">
            <a href={config.phoneHref} className="btn-primary w-full font-mono">
              <IconPhone size={18} /> {config.phone}
            </a>
            <div className="grid grid-cols-2 gap-2">
              <a href={botLink('contacts')} target="_blank" rel="noopener" className="btn-ghost">
                <IconTelegram size={20} className="text-accent" /> Telegram
              </a>
              <a href={config.viber} className="btn-ghost">
                <IconViber size={20} className="text-accent" /> Viber
              </a>
            </div>
          </div>
        </div>
        <div className="card overflow-hidden">
          <iframe
            title={`${config.brand} на карте`}
            src={mapsEmbed}
            className="block h-[300px] w-full md:h-full md:min-h-[380px]"
            loading="lazy"
            referrerPolicy="no-referrer-when-downgrade"
          />
        </div>
      </div>
    </section>
  );
}

export function Footer() {
  return (
    <footer className="border-t border-line bg-[#0E1118]">
      <div className="wrap space-y-1 py-8 text-[13px] text-muted">
        <p>
          <b className="text-ink">{config.brand}</b> · {config.address} · {config.phone}
        </p>
        <p>
          Демо-концепт, цены примерные ·{' '}
          <a href="https://guzerchuk.site" className="text-ink underline underline-offset-2">
            Дмитрий Гузерчук · guzerchuk.site
          </a>
        </p>
      </div>
    </footer>
  );
}

// Ссылка на КП: из /demo/youfix/site -> /demo/youfix/. Без basePath (свой домен) не показываем.
const PROPOSAL = (process.env.NEXT_PUBLIC_BASE_PATH ?? '').replace(/\/site$/, '/');

export function DemoBar() {
  return (
    <div className="fixed inset-x-0 bottom-0 z-40 flex h-[var(--bar-h)] items-center justify-center gap-2 border-t border-line bg-accent px-3 text-[12px] font-semibold text-accent-ink">
      <span className="shrink-0 whitespace-nowrap rounded bg-accent-ink px-1.5 py-0.5 font-mono text-[10px] uppercase tracking-wider text-accent">Демо-версия</span>
      <span className="min-w-0 truncate">демо-концепт, не официальный сайт</span>
      {PROPOSAL.length > 1 && (
        <a href={PROPOSAL} target="_top" className="shrink-0 underline underline-offset-2">
          к предложению
        </a>
      )}
    </div>
  );
}
