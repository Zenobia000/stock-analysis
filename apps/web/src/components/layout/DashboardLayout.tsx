import { type ReactNode } from 'react';
import { TabStrip } from './TabStrip';
import { StockBar } from './StockBar';

export function DashboardLayout({ children }: { children: ReactNode }) {
  return (
    <div className="flex flex-col h-screen bg-bg-base">
      <header className="shrink-0">
        <div className="bg-bg-surface border-b border-border-default px-3 py-1.5 flex items-center gap-3">
          <div className="font-bold text-sm tracking-wider text-accent-primary">
            UANALYZE<span className="text-accent-warm">/PRO</span>
          </div>
          <div className="text-text-muted text-2xs font-mono uppercase tracking-wider">
            Quant Terminal v2
          </div>
        </div>
        <TabStrip />
        <StockBar />
      </header>
      <main className="flex-1 overflow-y-auto p-2">{children}</main>
    </div>
  );
}
