import { useMemo, useState } from 'react';
import { KLineCanvas, type OHLCV, type OverlayLine, toTs } from './KLineCanvas';
import { SERIES_PALETTE } from '../../../../lib/echartsTheme';
import { OverlayLegend } from './OverlayLegend';
import type { BlockData } from '../../../../api/types';

/**
 * eventLabelKLine — mirrors OLD app/components/event_kline.py.
 * OHLCV from `mapping`; three overlay categories rendered with distinct dash/width:
 *   - `refline`    (MA-style)         → solid, width 1
 *   - `Line`       (TUMD highlights)  → solid, width 2
 *   - `tooltips`   (S/R points)       → dotted, width 1
 */

function extractOHLCV(data: BlockData): OHLCV[] {
  const top = (data.payload as any)?.data;
  if (!top) return [];
  const mapping = top.mapping ?? {};
  const series = top.data ?? {};

  const get = (key: string | undefined): Record<string, number> => {
    if (!key) return {};
    const s = series[key];
    return (s && s.Data && typeof s.Data === 'object') ? s.Data : {};
  };

  const open = get(mapping.open ?? mapping.Open);
  const high = get(mapping.high ?? mapping.High);
  const low = get(mapping.low ?? mapping.Low);
  const close = get(mapping.close ?? mapping.Close);
  const vol = get(mapping.volume ?? mapping.Volume);
  if (!Object.keys(close).length) return [];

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
  return candles;
}

function parseGroup(
  seriesDict: Record<string, any> | undefined,
  dateSet: Set<number>,
  startIdx: number,
  dash: OverlayLine['dash'],
  width: number,
  group: string,
): OverlayLine[] {
  if (!seriesDict || typeof seriesDict !== 'object') return [];
  const out: OverlayLine[] = [];
  let i = startIdx;
  for (const [name, raw] of Object.entries(seriesDict)) {
    if (!raw || typeof raw !== 'object') continue;
    const dataDict = raw.Data;
    if (!dataDict || typeof dataDict !== 'object') continue;

    const points: Array<{ time: any; value: number }> = [];
    for (const [p, v] of Object.entries(dataDict)) {
      const ts = toTs(p);
      const val = typeof v === 'number' ? v : parseFloat(v as string);
      if (ts == null || !Number.isFinite(val)) continue;
      // OLD filters to dates inside OHLCV range; mirror that
      if (!dateSet.has(ts as number)) continue;
      points.push({ time: ts, value: val });
    }
    points.sort((a, b) => (a.time as number) - (b.time as number));
    if (points.length === 0) continue;

    const unit = String((raw as any).UnitRef ?? '').replace(/[()]/g, '').trim();
    const label = (raw as any).ChineseAccount ?? (raw as any).EnglishAccount ?? name;
    out.push({
      label: unit ? `${label} (${unit})` : label,
      color: SERIES_PALETTE[i++ % SERIES_PALETTE.length],
      data: points,
      dash,
      width,
      group,
    });
  }
  return out;
}

export function EventKLineBlock({ data }: { data: BlockData }) {
  const ohlcv = useMemo(() => extractOHLCV(data), [data]);
  const [toggles, setToggles] = useState<Record<string, boolean>>({});

  const { overlays, title } = useMemo(() => {
    const top = (data.payload as any)?.data ?? {};
    const dateSet = new Set<number>(ohlcv.map((c) => c.time as number));

    // Original uanalyze rendering (confirmed via Playwright capture):
    //   - refline (MA): continuous lines drawn over the price action
    //   - Line (TUMD: 週守 / 月守 / 多攻 / 空守):
    //       horizontal price line at the latest value + label on the right axis
    //   - tooltips (S/R): same — horizontal reference levels
    const refline = parseGroup(top.refline, dateSet, 0, 'solid', 1, 'MA');
    const rawLine = parseGroup(top.Line, dateSet, refline.length, 'solid', 2, 'TUMD');
    const line = rawLine.map((ol) => ({
      ...ol,
      renderAs: 'priceLine' as const,
      dash: 'dashed' as const,
      width: 1,
    }));
    const rawTooltips = parseGroup(top.tooltips, dateSet, refline.length + rawLine.length, 'dotted', 1, 'S/R');
    const tooltips = rawTooltips.map((ol) => ({
      ...ol,
      renderAs: 'priceLine' as const,
      dash: 'dotted' as const,
      width: 1,
    }));

    const t = top.stock_name && top.stock_code
      ? `${top.stock_name} (${top.stock_code})`
      : undefined;

    return { overlays: [...refline, ...line, ...tooltips], title: t };
  }, [data, ohlcv]);

  const visibleOverlays = useMemo(
    () => overlays.map((o) => ({ ...o, visible: toggles[o.label] !== false })),
    [overlays, toggles],
  );

  if (ohlcv.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no OHLCV data</div>;
  }

  const handleToggle = (label: string) => {
    setToggles((prev) => ({ ...prev, [label]: prev[label] === false ? true : false }));
  };

  return (
    <div className="flex flex-col">
      <KLineCanvas ohlcv={ohlcv} overlays={visibleOverlays} height={440} showVolume title={title} />
      {overlays.length > 0 && (
        <div className="border-t border-border-subtle mt-1">
          <OverlayLegend overlays={overlays} toggles={toggles} onToggle={handleToggle} />
        </div>
      )}
    </div>
  );
}
