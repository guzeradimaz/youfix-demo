'use client';

import { useState } from 'react';
import { prices, type Model } from '@/lib/data';
import { byn, storageLabel, tradeInEstimate } from '@/lib/pricing';
import ModelPicker from './ModelPicker';
import { IconBack, QuizIcon } from './Icons';
import { useLead } from './Lead';

const QS = prices.tradeIn.questions;

export default function TradeIn() {
  const [model, setModel] = useState<Model | null>(null);
  const [storage, setStorage] = useState<number | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [step, setStep] = useState(0);
  const openLead = useLead();

  const pickModel = (m: Model | null) => {
    setModel(m);
    setStorage(m && m.storages.length === 1 ? m.storages[0] : null);
    setAnswers({});
    setStep(0);
  };

  const done = model && storage && step >= QS.length;
  const estimate = done ? tradeInEstimate(model, storage, answers) : 0;
  const q = QS[Math.min(step, QS.length - 1)];
  // Коды ответов для deep link бота: индексы вариантов, напр. "00120".
  const code = QS.map((qq) => Math.max(0, qq.options.findIndex((o) => o.id === answers[qq.id]))).join('');

  return (
    <section id="tradein" className="border-y border-line bg-[#0E1118]">
      <div className="wrap py-12 md:py-16">
        <div className="mb-5 flex items-end justify-between gap-4">
          <div>
            <h2 className="h2">Сдать в обмен</h2>
            <p className="mt-2 text-[15px] text-muted">5 вопросов - и видно, сколько дадим</p>
          </div>
          <span className="demo-tag hidden sm:inline-flex">оценка демо</span>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          <div className="card space-y-4 p-4 md:p-5">
            <ModelPicker value={model} onChange={pickModel} idPrefix="trade" />
            {model && (
              <div>
                <div className="mb-2 text-[15px] font-semibold">Память</div>
                <div className="flex flex-wrap gap-2">
                  {model.storages.map((s) => (
                    <button key={s} className={s === storage ? 'chip-on' : 'chip'} onClick={() => setStorage(s)}>
                      {storageLabel(s)}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>

          <div className="card p-4 md:p-5">
            {!model || !storage ? (
              <div className="flex h-full min-h-[180px] flex-col justify-center">
                <div className="flex gap-3 text-muted">
                  {QS.map((qq) => (
                    <QuizIcon key={qq.id} id={qq.icon} size={40} />
                  ))}
                </div>
                <p className="mt-4 text-[14px] text-muted">Модель и память</p>
              </div>
            ) : !done ? (
              <div>
                <div className="flex items-center justify-between">
                  <button
                    className="btn-sm border border-line bg-bg text-muted disabled:opacity-40"
                    disabled={step === 0}
                    onClick={() => setStep((s) => s - 1)}
                    aria-label="Назад"
                  >
                    <IconBack size={18} />
                  </button>
                  <div className="flex gap-1.5">
                    {QS.map((qq, i) => (
                      <span key={qq.id} className={`h-1.5 w-7 rounded-full ${i <= step ? 'bg-accent' : 'bg-line'}`} />
                    ))}
                  </div>
                  <span className="font-mono text-[12px] text-muted">
                    {step + 1}/{QS.length}
                  </span>
                </div>
                <div className="mt-4 flex items-center gap-4">
                  <div className="grid h-[76px] w-[76px] shrink-0 place-items-center rounded-card bg-bg">
                    <QuizIcon id={q.icon} size={60} />
                  </div>
                  <div className="text-[20px] font-bold leading-tight">{q.title}</div>
                </div>
                <div className="mt-4 grid gap-2">
                  {q.options.map((o) => (
                    <button
                      key={o.id}
                      className={`btn w-full justify-start ${answers[q.id] === o.id ? 'bg-accent text-accent-ink' : 'border border-line bg-bg hover:border-[#323A48]'}`}
                      onClick={() => {
                        setAnswers((a) => ({ ...a, [q.id]: o.id }));
                        setStep((s) => s + 1);
                      }}
                    >
                      {o.label}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              <div>
                <div className="eyebrow">Предварительно дадим</div>
                <div className="mt-1 text-[15px] text-muted">
                  {model.name}, {storageLabel(storage)}
                </div>
                <div className="mt-1 font-mono text-[34px] font-bold leading-tight">до {byn(estimate)}</div>
                <p className="mt-2 text-[13px] text-muted">Точно - после осмотра</p>
                <div className="mt-4 grid gap-2">
                  <button
                    className="btn-primary w-full"
                    onClick={() =>
                      openLead({
                        title: `Обмен: ${model.name}, ${storageLabel(storage)}`,
                        summary: `предварительно до ${byn(estimate)}`,
                        payload: { type: 'tradein', model: model.id, storage, answers, estimate: String(estimate) },
                        startParam: `t_${model.id}_${storage}_${code}`,
                      })
                    }
                  >
                    Оставить заявку
                  </button>
                  <button className="btn-ghost w-full" onClick={() => setStep(0)}>
                    Пройти заново
                  </button>
                </div>
              </div>
            )}
          </div>
        </div>
      </div>
    </section>
  );
}
