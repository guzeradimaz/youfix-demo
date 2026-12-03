'use client';

import { useMemo, useState } from 'react';
import { prices, type Model } from '@/lib/data';
import { searchModels } from '@/lib/pricing';
import { IconSearch } from './Icons';

export default function ModelPicker({
  value,
  onChange,
  idPrefix,
}: {
  value: Model | null;
  onChange: (m: Model | null) => void;
  idPrefix: string;
}) {
  const [brand, setBrand] = useState<string>('apple');
  const [q, setQ] = useState('');
  const [all, setAll] = useState(false);
  const list = useMemo(() => searchModels(q, q ? undefined : brand), [q, brand]);
  const LIMIT = 9;
  const shown = all || q ? list : list.slice(0, LIMIT);

  if (value) {
    const b = prices.brands.find((x) => x.id === value.brand);
    return (
      <div className="flex items-center justify-between gap-3 rounded-card border border-[rgba(47,107,255,.6)] bg-bg px-4 py-3">
        <div>
          <div className="eyebrow">{b?.name}</div>
          <div className="text-[18px] font-bold">{value.name}</div>
        </div>
        <button className="btn-sm border border-line bg-surface" onClick={() => onChange(null)}>
          Изменить
        </button>
      </div>
    );
  }

  return (
    <div>
      <div className="flex gap-2 overflow-x-auto pb-1" role="tablist">
        {prices.brands.map((b) => (
          <button
            key={b.id}
            role="tab"
            aria-selected={brand === b.id && !q}
            className={brand === b.id && !q ? 'chip-on' : 'chip'}
            onClick={() => {
              setBrand(b.id);
              setQ('');
              setAll(false);
            }}
          >
            {b.name}
          </button>
        ))}
      </div>
      <label className="relative mt-2.5 block" htmlFor={`${idPrefix}-q`}>
        <span className="pointer-events-none absolute left-4 top-1/2 -translate-y-1/2 text-muted">
          <IconSearch size={20} />
        </span>
        <input
          id={`${idPrefix}-q`}
          className="input pl-11"
          placeholder="Начните вводить: 13 pro, s23, note"
          value={q}
          onChange={(e) => setQ(e.target.value)}
          autoComplete="off"
        />
      </label>
      <div className="mt-2.5 flex flex-wrap gap-2">
        {shown.map((m) => (
          <button key={m.id} className="chip" onClick={() => onChange(m)}>
            {m.name}
          </button>
        ))}
        {!q && !all && list.length > LIMIT && (
          <button className="btn-sm text-accent" onClick={() => setAll(true)}>
            Ещё {list.length - LIMIT}
          </button>
        )}
        {list.length === 0 && (
          <div className="text-sm text-muted">Нет в списке - оставьте заявку, мастер подскажет цену.</div>
        )}
      </div>
    </div>
  );
}
