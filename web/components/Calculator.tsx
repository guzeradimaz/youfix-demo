'use client';

import { useEffect, useRef, useState } from 'react';
import { prices, type Model } from '@/lib/data';
import { byn, durationLabel, findFault, repairRange } from '@/lib/pricing';
import { botLink } from '@/lib/api';
import ModelPicker from './ModelPicker';
import { FaultIcon, IconClock, IconTelegram } from './Icons';
import { useLead } from './Lead';

function Step({ n, title, children, done }: { n: number; title: string; children: React.ReactNode; done?: boolean }) {
  return (
    <div className="border-t border-line pt-4 first:border-0 first:pt-0">
      <div className="mb-2.5 flex items-center gap-2.5">
        <span
          className={`grid h-6 w-6 place-items-center rounded-full font-mono text-[12px] font-bold ${
            done ? 'bg-accent text-accent-ink' : 'border border-line text-muted'
          }`}
        >
          {n}
        </span>
        <span className="text-[15px] font-semibold">{title}</span>
      </div>
      {children}
    </div>
  );
}

export default function Calculator() {
  const [model, setModel] = useState<Model | null>(null);
  const [faultId, setFaultId] = useState<string | null>(null);
  const resultRef = useRef<HTMLDivElement>(null);
  const openLead = useLead();

  const fault = faultId ? findFault(faultId) : undefined;
  const range = model && fault ? repairRange(model, fault.id) : null;

  useEffect(() => {
    if (range && resultRef.current && window.innerWidth < 768) {
      resultRef.current.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [model?.id, faultId]);

  return (
    <section id="repair" className="wrap py-12 md:py-16">
      <div className="mb-5 flex items-end justify-between gap-4">
        <div>
          <h2 className="h2">Цена ремонта</h2>
        </div>
        <span className="demo-tag">цены демо</span>
      </div>

      <div className="grid gap-4 md:grid-cols-[1.25fr_1fr]">
        <div className="card space-y-4 p-4 md:p-5">
          <Step n={1} title="Модель" done={!!model}>
            <ModelPicker value={model} onChange={setModel} idPrefix="calc" />
          </Step>
          <Step n={2} title="Поломка" done={!!fault}>
            <div className="grid grid-cols-2 gap-2 sm:grid-cols-3">
              {prices.faults.map((f) => {
                const on = f.id === faultId;
                return (
                  <button
                    key={f.id}
                    onClick={() => setFaultId(f.id)}
                    className={`flex min-h-[64px] items-center gap-2.5 rounded-btn border px-3 py-2 text-left transition-colors ${
                      on ? 'border-accent bg-accent text-accent-ink' : 'border-line bg-bg hover:border-[#323A48]'
                    }`}
                  >
                    <span className={on ? '' : 'text-accent'}>
                      <FaultIcon id={f.id} size={26} />
                    </span>
                    <span className="text-[14px] font-semibold leading-tight">{f.name}</span>
                  </button>
                );
              })}
            </div>
          </Step>
        </div>

        <div ref={resultRef} className="card flex flex-col p-4 md:sticky md:top-20 md:self-start md:p-5">
          <div className="eyebrow">Предварительно</div>
          {model && fault && range ? (
            <>
              <div className="mt-2 text-[15px] text-muted">
                {model.name} · {fault.name.toLowerCase()}
              </div>
              <div className="mt-1 font-mono text-[30px] font-bold leading-tight tracking-tight md:text-[34px]">
                от {range[0]} до {byn(range[1])}
              </div>
              <div className="mt-2 flex items-center gap-2 text-[15px]">
                <IconClock size={18} className="text-accent" />
                срок {durationLabel(fault)}
              </div>
              <p className="mt-3 text-[13px] text-muted">{fault.needsDiagnostics ? 'Точно - после диагностики' : 'Аналог или оригинал'}</p>
              <div className="mt-5 grid gap-2">
                <button
                  className="btn-primary w-full"
                  onClick={() =>
                    openLead({
                      title: `Ремонт: ${model.name} · ${fault.name}`,
                      summary: `от ${range[0]} до ${byn(range[1])} · ${durationLabel(fault)}`,
                      payload: { type: 'repair', model: model.id, fault: fault.id, estimate: `${range[0]}-${range[1]}` },
                      startParam: `r_${model.id}_${fault.id}`,
                    })
                  }
                >
                  Оставить заявку
                </button>
                <a className="btn-ghost w-full" href={botLink(`r_${model.id}_${fault.id}`)} target="_blank" rel="noopener">
                  <IconTelegram size={20} /> Фото в Telegram
                </a>
              </div>
            </>
          ) : (
            <div className="mt-3 flex-1">
              <div className="font-mono text-[30px] font-bold leading-tight text-[#4a4f56]">от ... до ... BYN</div>
              <p className="mt-3 text-[14px] text-muted">{model ? 'Выберите поломку' : 'Модель и поломка'}</p>
            </div>
          )}
        </div>
      </div>
    </section>
  );
}
