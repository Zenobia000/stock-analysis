import { useMemo, useState } from 'react';
import { KLineCanvas, type OHLCV, toTs } from './KLineCanvas';
import type { BlockData } from '../../../../api/types';

type Period = 'Daily' | 'Weekly' | 'Monthly';
const PERIODS: Period[] = ['Daily', 'Weekly', 'Monthly'];
const PERIOD_LABEL: Record<Period, string> = {
  Daily: '日線',
  Weekly: '週線',
  Monthly: '月線',
};
const WINDOW = 180; // OLD KLINE_THREE_WINDOW: keep last 180 periods

function extract(data: BlockData, period: Period): OHLCV[] {
  const bucket = (data.payload as any)?.data?.data?.[period];
  if (!bucket) return [];

  // Field names look like DailyOpen / WeeklyOpen / MonthlyOpen
  const get = (suffix: string): Record<string, number> => {
    const key = `${period}${suffix}`;
    const v = bucket[key];
    if (v && typeof v === 'object') return v;
    return {};
  };

  const open = get('Open');
  const high = get('High');
  const low = get('Low');
  const close = get('Close');
  const vol = get('TradingShares');

  const candles: OHLCV[] = [];
  for (const p of Object.keys(close)) {
    const ts = toTs(p);
    if (ts == null) continue;
    const c = +close[p];
    if (!Number.isFinite(c)) continue;
    candles.push({
      time: ts,
      open: +open[p] || c,
      high: +high[p] || c,
      low: +low[p] || c,
      close: c,
      volume: +vol[p] || 0,
    });
  }
  candles.sort((a, b) => (a.time as number) - (b.time as number));
  // OLD trims to last WINDOW periods to keep render snappy
  return candles.slice(-WINDOW);
}

export function KLineThreeBlock({ data }: { data: BlockData }) {
  const [active, setActive] = useState<Period>('Daily');
  const series = useMemo(() => extract(data, active), [data, active]);
  const top = (data.payload as any)?.data ?? {};
  const stockTitle = top.stock_name && top.stock_code
    ? `${top.stock_name} (${top.stock_code}) · ${PERIOD_LABEL[active]}`
    : PERIOD_LABEL[active];

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-1">
        {PERIODS.map((p) => (
          <button
            key={p}
            onClick={() => setActive(p)}
            className={
              'px-2 py-0.5 text-2xs uppercase tracking-wider font-mono rounded-sm transition-colors ' +
              (p === active
                ? 'bg-accent-primary/20 text-accent-primary'
                : 'bg-bg-elevated text-text-secondary hover:bg-bg-hover')
            }
          >
            {PERIOD_LABEL[p]}
          </button>
        ))}
        <span className="ml-auto text-2xs text-text-muted font-mono">
          {series.length} bars
        </span>
      </div>
      {series.length > 0 ? (
        <KLineCanvas ohlcv={series} height={320} showVolume title={stockTitle} />
      ) : (
        <div className="text-2xs text-text-muted py-2">no {PERIOD_LABEL[active]} data</div>
      )}
    </div>
  );
}
