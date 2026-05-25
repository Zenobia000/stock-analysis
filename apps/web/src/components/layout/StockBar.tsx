import { useState, type FormEvent } from 'react';
import { useStockStore } from '../../lib/stockStore';

export function StockBar() {
  const { stockId, recentStocks, setStockId } = useStockStore();
  const [draft, setDraft] = useState(stockId);

  const submit = (e: FormEvent) => {
    e.preventDefault();
    setStockId(draft);
  };

  return (
    <div className="bg-bg-surface border-b border-border-subtle px-3 py-2 flex items-center gap-3">
      <form onSubmit={submit} className="flex items-center gap-2">
        <label className="text-2xs uppercase tracking-wider text-text-muted font-mono">
          Stock
        </label>
        <input
          type="text"
          value={draft}
          onChange={(e) => setDraft(e.target.value)}
          className={[
            'w-24 px-2 py-1 rounded-sm font-mono text-sm',
            'bg-bg-base border border-border-default',
            'text-text-primary',
            'focus:outline-none focus:border-accent-primary',
          ].join(' ')}
          placeholder="2330"
          maxLength={6}
        />
        <button
          type="submit"
          className={[
            'px-2.5 py-1 text-2xs uppercase tracking-wider font-medium rounded-sm',
            'bg-accent-primary/15 text-accent-primary',
            'hover:bg-accent-primary/25 transition-colors',
          ].join(' ')}
        >
          Set
        </button>
      </form>

      <div className="text-text-muted text-2xs">|</div>

      <div className="flex items-center gap-1">
        <span className="text-2xs uppercase tracking-wider text-text-muted font-mono mr-1">
          Recent
        </span>
        {recentStocks.map((s) => (
          <button
            key={s}
            onClick={() => {
              setDraft(s);
              setStockId(s);
            }}
            className={[
              'px-2 py-0.5 font-mono text-2xs rounded-sm transition-colors',
              s === stockId
                ? 'bg-accent-primary/20 text-accent-primary'
                : 'bg-bg-elevated text-text-secondary hover:bg-bg-hover',
            ].join(' ')}
          >
            {s}
          </button>
        ))}
      </div>

      <div className="ml-auto text-text-muted text-2xs font-mono">
        UTC+8 · stock terminal
      </div>
    </div>
  );
}
