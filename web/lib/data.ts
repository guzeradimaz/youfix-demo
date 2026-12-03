import pricesJson from '@/data/prices.json';
import catalogJson from '@/data/catalog.json';
import configJson from '@/data/config.json';
import ordersJson from '@/data/orders.json';

export type Range = [number, number];
export type Brand = { id: string; name: string };
export type Fault = { id: string; name: string; hint: string; minutes: Range; needsDiagnostics?: boolean };
export type Model = {
  id: string;
  brand: string;
  name: string;
  class: string;
  storages: number[];
  tradeIn: Record<string, number>;
  prices?: Record<string, Range>;
};
export type Option = { id: string; label: string; k: number };
export type Question = { id: string; title: string; icon: string; options: Option[] };
export type Prices = {
  currency: string;
  brands: Brand[];
  faults: Fault[];
  classes: Record<string, Record<string, Range>>;
  models: Model[];
  tradeIn: { roundTo: number; questions: Question[] };
};
export type StockItem = {
  id: string;
  brand: string;
  model: string;
  storage: number;
  condition: string;
  battery: number;
  price: number;
  color: string;
};
export type Stage = 'accepted' | 'diagnostics' | 'waiting_parts' | 'ready';
export type Order = { no: number; model: string; fault: string; stage: Stage; created?: string; eta?: string };

export const prices = pricesJson as unknown as Prices;
export const catalog = (catalogJson as { items: StockItem[] }).items;
export const config = configJson;
export const demoOrders = (ordersJson as { orders: Order[] }).orders;
