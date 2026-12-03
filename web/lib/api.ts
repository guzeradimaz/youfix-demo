import { config, demoOrders, type Order } from './data';

// API бота: по умолчанию /demo/youfix/api/... (NEXT_PUBLIC_API_BASE в next.config.mjs).
// На VPS nginx проксирует /demo/youfix/api/ на HTTP-сервер бота (см. bot/README.md).
function apiUrl(path: string) {
  const base = process.env.NEXT_PUBLIC_API_BASE ?? '/api';
  return `${base}/${path}`;
}

async function withTimeout<T>(p: (signal: AbortSignal) => Promise<T>, ms = 4000): Promise<T> {
  const ctl = new AbortController();
  const t = setTimeout(() => ctl.abort(), ms);
  try {
    return await p(ctl.signal);
  } finally {
    clearTimeout(t);
  }
}

export type LeadType = 'repair' | 'tradein' | 'buy';
export type LeadPayload = {
  type: LeadType;
  name: string;
  phone: string;
  comment?: string;
  model?: string;
  fault?: string;
  storage?: number;
  answers?: Record<string, string>;
  stockId?: string;
  estimate?: string;
  website?: string; // honeypot
};
export type LeadResult = { ok: boolean; id: string; delivered: boolean };

export async function sendLead(payload: LeadPayload): Promise<LeadResult> {
  try {
    const res = await withTimeout((signal) =>
      fetch(apiUrl('lead'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
        signal,
      }),
    );
    if (res.ok) {
      const data = (await res.json()) as { id?: string | number };
      if (data.id !== undefined) return { ok: true, id: String(data.id), delivered: true };
    }
  } catch {
    /* бот ещё не задеплоен - показываем успех и ссылку в Telegram */
  }
  return { ok: true, id: `w${Date.now().toString(36)}`, delivered: false };
}

export async function fetchOrder(no: number): Promise<{ order: Order | null; live: boolean }> {
  try {
    const res = await withTimeout((signal) => fetch(apiUrl(`order/${no}`), { signal }), 3000);
    if (res.ok) {
      const data = (await res.json()) as Order;
      if (data && data.no === no) return { order: data, live: true };
    }
    if (res.status === 404 && res.headers.get('content-type')?.includes('json')) {
      return { order: null, live: true };
    }
  } catch {
    /* API недоступен - демо-данные */
  }
  return { order: demoOrders.find((o) => o.no === no) ?? null, live: false };
}

export const botLink = (start?: string) =>
  `https://t.me/${config.botUsername}${start ? `?start=${encodeURIComponent(start)}` : ''}`;
