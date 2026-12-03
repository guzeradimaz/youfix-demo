'use client';

import { useEffect, useState } from 'react';
import StatusCheck from '@/components/StatusCheck';

export default function StatusFromQuery() {
  const [order, setOrder] = useState<string | null>(null);
  useEffect(() => {
    setOrder(new URLSearchParams(window.location.search).get('order') ?? '');
  }, []);
  if (order === null) return <div className="wrap py-8 text-muted">Загрузка...</div>;
  return <StatusCheck initial={order || undefined} asPage />;
}
