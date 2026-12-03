'use client';

import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from 'react';
import { botLink, sendLead, type LeadPayload } from '@/lib/api';
import { IconCheck, IconClose, IconTelegram } from './Icons';

export type LeadDraft = {
  payload: Omit<LeadPayload, 'name' | 'phone'>;
  title: string; // "Ремонт: iPhone 13 · Экран"
  summary: string; // "от 260 до 450 BYN · ~1 час"
  comment?: string;
  startParam: string; // deep link fallback, если сайт не достучался до бота
};

const Ctx = createContext<(d: LeadDraft) => void>(() => {});
export const useLead = () => useContext(Ctx);

export function LeadProvider({ children }: { children: ReactNode }) {
  const [draft, setDraft] = useState<LeadDraft | null>(null);
  const open = useCallback((d: LeadDraft) => setDraft(d), []);
  return (
    <Ctx.Provider value={open}>
      {children}
      {draft && <LeadSheet key={draft.startParam + draft.title} draft={draft} onClose={() => setDraft(null)} />}
    </Ctx.Provider>
  );
}

const digits = (s: string) => s.replace(/\D/g, '');

function LeadSheet({ draft, onClose }: { draft: LeadDraft; onClose: () => void }) {
  const [name, setName] = useState('');
  const [phone, setPhone] = useState('+375 ');
  const [comment, setComment] = useState(draft.comment ?? '');
  const [hp, setHp] = useState('');
  const [state, setState] = useState<'form' | 'sending' | 'done'>('form');
  const [result, setResult] = useState<{ id: string; delivered: boolean } | null>(null);
  const [err, setErr] = useState('');

  useEffect(() => {
    const prev = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', onKey);
    return () => {
      document.body.style.overflow = prev;
      window.removeEventListener('keydown', onKey);
    };
  }, [onClose]);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const d = digits(phone);
    if (name.trim().length < 2) return setErr('Как к вам обращаться?');
    if (d.length < 9 || d.length > 15) return setErr('Проверьте номер телефона');
    setErr('');
    setState('sending');
    const r = await sendLead({ ...draft.payload, name: name.trim(), phone: phone.trim(), comment: comment.trim(), website: hp });
    setResult(r);
    setState('done');
  }

  const tg = result?.delivered ? botLink(`lead_${result.id}`) : botLink(draft.startParam);

  return (
    <div className="fixed inset-0 z-50 flex items-end justify-center bg-black/70 md:items-center" onClick={onClose}>
      <div
        role="dialog"
        aria-modal="true"
        aria-label="Заявка"
        className="max-h-[92dvh] w-full overflow-y-auto rounded-t-[22px] border border-line bg-surface p-4 pb-6 md:max-w-[440px] md:rounded-[22px] md:p-6"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="mb-3 flex items-start justify-between gap-3">
          <div>
            <div className="eyebrow">{state === 'done' ? 'Готово' : 'Заявка мастеру'}</div>
            <div className="mt-1 text-[18px] font-bold leading-tight">{draft.title}</div>
            <div className="mt-1 font-mono text-[13px] text-accent">{draft.summary}</div>
          </div>
          <button className="btn-sm border border-line bg-bg text-muted" onClick={onClose} aria-label="Закрыть">
            <IconClose size={18} />
          </button>
        </div>

        {state !== 'done' ? (
          <form onSubmit={submit} className="space-y-2.5" noValidate>
            <input className="input" placeholder="Имя" autoComplete="given-name" value={name} onChange={(e) => setName(e.target.value)} maxLength={60} />
            <input
              className="input font-mono"
              placeholder="+375 __ ___-__-__"
              inputMode="tel"
              autoComplete="tel"
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
              maxLength={20}
            />
            <textarea
              className="input h-[84px] resize-none py-3"
              placeholder="Комментарий (необязательно)"
              value={comment}
              onChange={(e) => setComment(e.target.value)}
              maxLength={500}
            />
            <input className="hidden" tabIndex={-1} autoComplete="off" value={hp} onChange={(e) => setHp(e.target.value)} name="website" aria-hidden />
            {err && <div className="text-sm text-warn">{err}</div>}
            <button className="btn-primary w-full" disabled={state === 'sending'}>
              {state === 'sending' ? 'Отправляем...' : 'Отправить заявку'}
            </button>
            <p className="text-center text-[12px] text-muted">Мастер перезвонит</p>
          </form>
        ) : (
          <div className="space-y-3">
            <div className="flex items-center gap-3 rounded-card border border-line bg-bg p-3.5">
              <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-ok text-bg">
                <IconCheck size={22} />
              </span>
              <div className="text-[14px] leading-snug">
                <b>Заявка принята.</b> Мастер перезвонит.
              </div>
            </div>
            <a className="btn-primary w-full" href={tg} target="_blank" rel="noopener">
              <IconTelegram size={20} /> Продолжить в Telegram
            </a>
            <button className="btn-ghost w-full" onClick={onClose}>
              Закрыть
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
