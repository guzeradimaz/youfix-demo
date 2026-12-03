import type { Metadata, Viewport } from 'next';
import './globals.css';
import { config } from '@/lib/data';

const SITE = config.siteUrl; // абсолютный адрес для OG
const title = `${config.brand} - ремонт смартфонов у вокзала до ${config.closeTime} (демо)`;
const description = `Калькулятор ремонта, обмен телефона, б/у в наличии и статус заказа онлайн. ${config.city}, ${config.address}. Демо-концепт.`;

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title,
  description,
  robots: { index: false, follow: false },
  openGraph: {
    type: 'website',
    url: SITE,
    title,
    description,
    locale: 'ru_RU',
    images: [{ url: `${SITE}og.png`, width: 1200, height: 630, alt: config.brand }],
  },
  twitter: { card: 'summary_large_image', title, description, images: [`${SITE}og.png`] },
  icons: { icon: `${process.env.NEXT_PUBLIC_BASE_PATH ?? ''}/icon.svg` },
};

export const viewport: Viewport = {
  width: 'device-width',
  initialScale: 1,
  themeColor: '#0A0C11',
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ru">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="" />
        <link
          rel="stylesheet"
          href="https://fonts.googleapis.com/css2?family=Onest:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;700&display=swap"
        />
      </head>
      <body>{children}</body>
    </html>
  );
}
