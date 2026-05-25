import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface StockStore {
  stockId: string;
  recentStocks: string[];
  setStockId: (id: string) => void;
}

export const useStockStore = create<StockStore>()(
  persist(
    (set, get) => ({
      stockId: '1101',
      recentStocks: ['1101', '2330', '2454', '3008'],
      setStockId: (id) => {
        const next = id.trim();
        if (!next) return;
        const recent = [next, ...get().recentStocks.filter((s) => s !== next)].slice(0, 8);
        set({ stockId: next, recentStocks: recent });
      },
    }),
    { name: 'stock-store' },
  ),
);
