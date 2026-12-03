'use client';

import { useMemo, useState } from 'react';
import { catalog, prices } from '@/lib/data';
import { byn, storageLabel } from '@/lib/pricing';
import PhoneArt from './PhoneArt';
import { useLead } from './Lead';

const PRICE = [
  { id: 'all', label: 'Любая цена', test: () => true },
  { id: 'lo', label: 'до 800', test: (p: number) => p <= 800 },
  { id: 'mid', label: '800-1500', test: (p: number) => p > 800 && p <= 1500 },
  { id: 'hi', label: 'от 1500', test: (p: number) => p > 1500 },
];
const STORAGE = [
  { id: 'all', label: 'Любая память', test: () => true },
  { id: '128', label: '128 ГБ', test: (s: number) => s === 128 },
  { id: '256', label: '256 ГБ+', test: (s: number) => s >= 256 },
];

function Select<T extends { id: string; label: string }>({
  value,
  options,
  onChange,
  label,
}: {
  value: string;
  options: T[];
  onChange: (v: string) => void;
  label: string;
}) {
  return (
    <select
      aria-label={label}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      className="h-10 min-w-0 flex-1 appearance-none rounded-[12px] border border-line bg-surface px-3 text-sm font-semibold text-ink outline-none focus:border-accent"
    >
      {options.map((o) => (
        <option key={o.id} value={o.id}>
          {o.label}
        </option>
      ))}
    </select>
  );
}

export default function Catalog() {
  const [brand, setBrand] = useState('all');
  const [price, setPrice] = useState('all');
  const [storage, setStorage] = useState('all');
  const openLead = useLead();

  const items = useMemo(() => {
    const pt = PRICE.find((p) => p.id === price)!.test;
    const st = STORAGE.find((s) => s.id === storage)!.test;
    return catalog.filter((i) => (brand === 'all' || i.brand === brand) && pt(i.price) && st(i.storage));
  }, [brand, price, storage]);

  return (
    <section id="stock" className="wrap py-12 md:py-16">
      <div className="mb-5 flex items-end justify-between gap-4">
        <div>
          <h2 className="h2">Б/у в наличии</h2>
        </div>
        <span className="demo-tag">наличие демо</span>
      </div>

      <div className="flex gap-2 overflow-x-auto pb-1">
        {[{ id: 'all', name: 'Все' }, ...prices.brands].map((b) => (
          <button key={b.id} className={brand === b.id ? 'chip-on' : 'chip'} onClick={() => setBrand(b.id)}>
            {b.name}
          </button>
        ))}
      </div>
      <div className="mt-2 flex gap-2">
        <Select label="Цена" value={price} options={PRICE} onChange={setPrice} />
        <Select label="Память" value={storage} options={STORAGE} onChange={setStorage} />
      </div>

      <div className="mt-4 grid grid-cols-2 gap-2.5 md:grid-cols-3 lg:grid-cols-4 md:gap-4">
        {items.map((i) => (
          <article key={i.id} className="card flex flex-col overflow-hidden">
            <PhoneArt brand={i.brand} model={i.model} color={i.color} className="aspect-[4/3] w-full" />
            <div className="flex flex-1 flex-col p-3">
              <h3 className="text-[15px] font-bold leading-tight">{i.model}</h3>
              <div className="mt-0.5 text-[12px] text-muted">
                {storageLabel(i.storage)} · {i.color}
              </div>
              <dl className="mt-2 space-y-0.5 text-[12px]">
                <div className="flex justify-between gap-2">
                  <dt className="text-muted">Состояние</dt>
                  <dd>{i.condition}</dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-muted">Батарея</dt>
                  <dd className="font-mono">{i.battery}%</dd>
                </div>
                <div className="flex justify-between gap-2">
                  <dt className="text-muted">Гарантия</dt>
                  <dd>уточняется</dd>
                </div>
              </dl>
              <div className="mt-auto pt-3">
                <div className="font-mono text-[18px] font-bold">{byn(i.price)}</div>
                <button
                  className="btn-sm mt-2 w-full border border-line bg-bg hover:border-accent"
                  onClick={() =>
                    openLead({
                      title: `Б/у: ${i.model}, ${storageLabel(i.storage)}`,
                      summary: `${byn(i.price)} · ${i.condition.toLowerCase()}, батарея ${i.battery}%`,
                      payload: { type: 'buy', stockId: i.id, estimate: String(i.price) },
                      startParam: `b_${i.id}`,
                    })
                  }
                >
                  Отложить
                </button>
              </div>
            </div>
          </article>
        ))}
      </div>
      {items.length === 0 && <p className="mt-6 text-center text-muted">Ничего не нашлось - смягчите фильтры.</p>}
    </section>
  );
}
