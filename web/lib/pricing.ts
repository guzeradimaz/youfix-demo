// Логика цен и trade-in. Зеркало bot/youfix_bot/pricing.py - меняете здесь, меняйте и там.
import { prices, type Fault, type Model, type Range, type Stage } from './data';

export const STAGES: { id: Stage; label: string }[] = [
  { id: 'accepted', label: 'Принят' },
  { id: 'diagnostics', label: 'Диагностика' },
  { id: 'waiting_parts', label: 'Ждём запчасть' },
  { id: 'ready', label: 'Готов' },
];

export const findModel = (id: string) => prices.models.find((m) => m.id === id);
export const findFault = (id: string) => prices.faults.find((f) => f.id === id);

export function searchModels(query: string, brand?: string): Model[] {
  const q = query.trim().toLowerCase().replace(/\s+/g, ' ');
  return prices.models.filter((m) => {
    if (brand && m.brand !== brand) return false;
    if (!q) return true;
    const hay = `${m.name} ${m.id.replace(/-/g, ' ')}`.toLowerCase();
    return q.split(' ').every((part) => hay.includes(part));
  });
}

export function repairRange(model: Model, faultId: string): Range {
  const override = model.prices?.[faultId];
  if (override) return override;
  const byClass = prices.classes[model.class]?.[faultId];
  if (!byClass) throw new Error(`no price for ${model.id}/${faultId}`);
  return byClass;
}

export function plural(n: number, one: string, few: string, many: string): string {
  if (!Number.isInteger(n)) return few;
  const m10 = n % 10;
  const m100 = n % 100;
  if (m10 === 1 && m100 !== 11) return one;
  if (m10 >= 2 && m10 <= 4 && (m100 < 12 || m100 > 14)) return few;
  return many;
}

export function durationLabel(fault: Fault): string {
  const hi = fault.minutes[1];
  if (hi >= 1440) {
    const days = Math.ceil(hi / 1440);
    return `до ${days} ${days === 1 ? 'дня' : 'дней'}`;
  }
  if (hi >= 60) {
    const hours = Math.round((hi / 60) * 2) / 2;
    return `~${String(hours).replace('.', ',')} ${plural(hours, 'час', 'часа', 'часов')}`;
  }
  return `~${hi} ${plural(hi, 'минута', 'минуты', 'минут')}`;
}

export type TradeAnswers = Record<string, string>;

export function tradeInEstimate(model: Model, storage: number, answers: TradeAnswers): number {
  const base = model.tradeIn[String(storage)];
  if (base === undefined) throw new Error(`no trade-in price for ${model.id} ${storage}`);
  let k = 1;
  for (const q of prices.tradeIn.questions) {
    const opt = q.options.find((o) => o.id === answers[q.id]);
    if (!opt) throw new Error(`no answer for ${q.id}`);
    k *= opt.k;
  }
  const step = prices.tradeIn.roundTo;
  return Math.floor((base * k) / step) * step;
}

export const storageLabel = (gb: number) => (gb >= 1024 ? `${gb / 1024} ТБ` : `${gb} ГБ`);
export const byn = (n: number) => `${n.toLocaleString('ru-RU').replace(/ /g, ' ')} BYN`;
