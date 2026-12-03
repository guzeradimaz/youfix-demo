/** @type {import('next').NextConfig} */
// basePath: сайт живёт по адресу guzerchuk.site/demo/youfix/site/ (в корне /demo/youfix/ лежит КП и эмулятор бота).
// Для своего домена (Vercel и т.п.) уберите basePath или задайте NEXT_PUBLIC_BASE_PATH="".
const basePath = process.env.NEXT_PUBLIC_BASE_PATH ?? '/demo/youfix/site';
// API бота (POST lead, GET order). На VPS nginx проксирует /demo/youfix/api/ на бота.
const apiBase = process.env.NEXT_PUBLIC_API_BASE ?? '/demo/youfix/api';

const nextConfig = {
  output: 'export',
  basePath,
  trailingSlash: true,
  images: { unoptimized: true },
  env: { NEXT_PUBLIC_BASE_PATH: basePath, NEXT_PUBLIC_API_BASE: apiBase },
};

export default nextConfig;
