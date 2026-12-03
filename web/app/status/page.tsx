import type { Metadata } from 'next';
import { DemoBar, Footer, Header } from '@/components/Sections';
import StatusFromQuery from './StatusFromQuery';

export const metadata: Metadata = { title: 'Статус ремонта (демо)' };

// Ссылка для клиента: /demo/youfix/status/?order=1024 (бот выдаёт её при создании заказа).
export default function StatusPage() {
  return (
    <>
      <Header home={false} />
      <main className="min-h-[60vh]">
        <StatusFromQuery />
        <div className="wrap pb-10">
          <a href="../" className="btn-ghost">
            На главную
          </a>
        </div>
      </main>
      <Footer />
      <DemoBar />
    </>
  );
}
