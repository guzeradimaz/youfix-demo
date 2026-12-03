'use client';

import { useEffect, useState } from 'react';
import { fetchOrder, botLink } from '@/lib/api';
import { config, demoOrders, type Order } from '@/lib/data';
import { STAGES, findFault } from '@/lib/pricing';
import { IconCheck, IconTelegram } from './Icons';

export default function StatusCheck({ initial, asPage = false }: { initial?: string; asPage?: boolean }) {
  const [no, setNo] = useState(initial ?? '');
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<{ order: Order | null; live: boolean; asked: number } | null>(null);

  async function check(value: string) {
    const n = parseInt(value.replace(/\D/g, ''), 10);
    if (!n) return;
    setBusy(true);
    const r = await fetchOrder(n);
    setRes({ ...r, asked: n });
    setBusy(false);
  }

  useEffect(() => {
    if (initial) check(initial);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initial]);

  const order = res?.order;
  const idx = order ? STAGES.findIndex((s) => s.id === order.stage) : -1;
  const ready = order?.stage === 'ready';

  return (
    <section id="status" className={asPage ? 'wrap py-8' : 'wrap py-12 md:py-16'}>
      <h2 className="h2">{asPage ? 'Ваш заказ' : 'Готов ли ремонт?'}</h2>
      <p className="mt-2 text-[15px] text-muted">Номер - на квитанции</p>

      <div className="mt-5 grid gap-4 md:grid-cols-2">
        <div className="card p-4 md:p-5">
          <form
            className="flex gap-2"
            onSubmit={(e) => {
              e.preventDefault();
              check(no);
            }}
          >
            <input
              className="input font-mono text-[18px]"
              inputMode="numeric"
              placeholder="Номер заказа"
              value={no}
              onChange={(e) => setNo(e.target.value)}
              maxLength={8}
              aria-label="Номер заказа"
            />
            <button className="btn-primary" disabled={busy}>
              {busy ? '...' : 'Проверить'}
            </button>
          </form>
          <div className="mt-3 flex flex-wrap items-center gap-2 text-[13px] text-muted">
            <span>демо: попробуйте</span>
            {demoOrders.map((o) => (
              <button
                key={o.no}
                className="btn-sm h-8 border border-dashed border-line font-mono text-ink"
                onClick={() => {
                  setNo(String(o.no));
                  check(String(o.no));
                }}
              >
                {o.no}
              </button>
            ))}
          </div>
        </div>

        <div className="card p-4 md:p-5" aria-live="polite">
          {!res ? (
            <div className="grid grid-cols-4 gap-1.5">
              {STAGES.map((s) => (
                <div key={s.id}>
                  <div className="h-1.5 rounded-full bg-line" />
                  <div className="mt-2 text-[12px] leading-tight text-muted">{s.label}</div>
                </div>
              ))}
            </div>
          ) : !order ? (
            <div>
              <div className="text-[17px] font-bold">Заказ {res.asked} не найден</div>
              <p className="mt-1 text-[14px] text-muted">Позвоните: {config.phone}</p>
            </div>
          ) : (
            <div>
              <div className="flex items-baseline justify-between gap-2">
                <div className="font-mono text-[20px] font-bold">№ {order.no}</div>
                <div className="text-[13px] text-muted">
                  {order.model} · {findFault(order.fault)?.name.toLowerCase() ?? order.fault}
                </div>
              </div>
              <ol className="mt-4 grid grid-cols-4 gap-1.5">
                {STAGES.map((s, i) => (
                  <li key={s.id}>
                    <div className={`h-1.5 rounded-full ${i <= idx ? (ready ? 'bg-ok' : 'bg-accent') : 'bg-line'}`} />
                    <div className={`mt-2 text-[12px] leading-tight ${i === idx ? 'font-bold text-ink' : 'text-muted'}`}>{s.label}</div>
                  </li>
                ))}
              </ol>
              <div className={`mt-4 flex items-center gap-3 rounded-btn p-3 ${ready ? 'bg-[rgba(76,211,138,.15)]' : 'bg-bg'}`}>
                {ready && (
                  <span className="grid h-8 w-8 shrink-0 place-items-center rounded-full bg-ok text-bg">
                    <IconCheck size={18} />
                  </span>
                )}
                <div className="text-[14px] leading-snug">
                  {ready ? (
                    <b>Готово, можно забирать до {config.closeTime}</b>
                  ) : (
                    <>
                      <b>{STAGES[idx]?.label}.</b> {order.eta ? `Ориентир: ${order.eta}.` : ''}
                    </>
                  )}
                </div>
              </div>
              <a className="btn-ghost mt-3 w-full" href={botLink(`order_${order.no}`)} target="_blank" rel="noopener">
                <IconTelegram size={20} /> «Готово» в Telegram
              </a>
              
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
