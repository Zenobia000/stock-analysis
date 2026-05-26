import { useMemo, useState } from 'react';
import { KLineCanvas, type OHLCV, type OverlayLine, toTs } from './KLineCanvas';
import { SERIES_PALETTE } from '../../../../lib/echartsTheme';
import { OverlayLegend } from './OverlayLegend';
import type { BlockData } from '../../../../api/types';

function extractOHLCV(data: BlockData): OHLCV[] {
  const top = (data.payload as any)?.data;
  if (!top) return [];
  const mapping = top.mapping ?? {};
  const series = top.data ?? {};

  const oKey = mapping.open;
  const hKey = mapping.high;
  const lKey = mapping.low;
  const cKey = mapping.close;
  const vKey = mapping.volume;
  if (!cKey) return [];

  const get = (key: string | undefined): Record<string, number> => {
    if (!key) return {};
    const s = series[key];
    return (s && s.Data && typeof s.Data === 'object') ? s.Data : {};
  };

  const open = get(oKey);
  const high = get(hKey);
  const low = get(lKey);
  const close = get(cKey);
  const vol = get(vKey);

  const periods = Object.keys(close);
  const candles: OHLCV[] = [];
  for (const p of periods) {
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

function extractOverlays(data: BlockData): OverlayLine[] {
  const top = (data.payload as any)?.data;
  const refline = top?.refline;
  if (!refline || typeof refline !== 'object') return [];

  const overlays: OverlayLine[] = [];
  let i = 0;
  for (const [name, raw] of Object.entries(refline as Record<string, any>)) {
    const dataDict = raw?.Data ?? raw;
    if (!dataDict || typeof dataDict !== 'object') continue;
    const points: Array<{ time: any; value: number }> = [];
    for (const [p, v] of Object.entries(dataDict)) {
      const ts = toTs(p);
      const val = typeof v === 'number' ? v : parseFloat(v as string);
      if (ts != null && Number.isFinite(val)) points.push({ time: ts, value: val });
    }
    points.sort((a, b) => (a.time as number) - (b.time as number));
    if (points.length > 0) {
      overlays.push({
        label: raw?.ChineseAccount ?? name,
        color: SERIES_PALETTE[i++ % SERIES_PALETTE.length],
        data: points,
        group: 'MA',
      });
    }
  }
  return overlays;
}

export function KLineBlock({ data }: { data: BlockData }) {
  const ohlcv = useMemo(() => extractOHLCV(data), [data]);
  const overlays = useMemo(() => extractOverlays(data), [data]);
  const [toggles, setToggles] = useState<Record<string, boolean>>({});

  const visibleOverlays = useMemo(
    () => overlays.map((o) => ({ ...o, visible: toggles[o.label] !== false })),
    [overlays, toggles],
  );

  if (ohlcv.length === 0) return <div className="text-2xs text-text-muted py-2">no OHLCV data</div>;
  const top = (data.payload as any)?.data ?? {};
  const title = top.stock_name && top.stock_code
    ? `${top.stock_name} (${top.stock_code})`
    : undefined;

  const handleToggle = (label: string) => {
    setToggles((prev) => ({ ...prev, [label]: prev[label] === false ? true : false }));
  };

  return (
    <div className="flex flex-col">
      <KLineCanvas ohlcv={ohlcv} overlays={visibleOverlays} height={420} showVolume title={title} />
      {overlays.length > 0 && (
        <div className="border-t border-border-subtle mt-1">
          <OverlayLegend overlays={overlays} toggles={toggles} onToggle={handleToggle} />
        </div>
      )}
    </div>
  );
}
