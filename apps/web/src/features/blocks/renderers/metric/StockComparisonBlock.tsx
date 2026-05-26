import { useMemo } from 'react';
import type { BlockData } from '../../../../api/types';
import { Badge } from '../../../../components/ui/Badge';
import { fmtValue, periodDisplay } from '../../../../lib/format';

/**
 * stockComparison — mirrors OLD app/components/stock_comparison.py.
 * Backend has already done the two-stage fetch and attached
 * `payload.compare = { columns: [{stock_id, name, metrics, error}], peer_count, target_stock_id }`.
 */

interface MetricRow {
  code: string;
  label: string;
  english: string;
  unit: string;
  order: number;
  latestPeriod: string;
}

interface CompareColumn {
  stock_id: string;
  name: string;
  metrics: Record<string, any>;
  error: string | null;
}

function buildRows(columns: CompareColumn[]): MetricRow[] {
  const seen = new Map<string, MetricRow>();
  for (const c of columns) {
    if (!c.metrics || typeof c.metrics !== 'object') continue;
    for (const [code, series] of Object.entries(c.metrics)) {
      if (!series || typeof series !== 'object') continue;
      if (seen.has(code)) continue;
      const s = series as any;
      seen.set(code, {
        code,
        label: s.ChineseAccount ?? code,
        english: String(s.EnglishAccount ?? ''),
        unit: String(s.UnitRef ?? '').replace(/[()]/g, '').trim(),
        order: Number(s.Order ?? 0),
        latestPeriod: '',
      });
    }
  }
  const ordered = [...seen.values()].sort((a, b) => a.order - b.order);

  // compute latest period across all columns per metric
  const out: MetricRow[] = [];
  for (const row of ordered) {
    let latest = '';
    for (const c of columns) {
      const s = (c.metrics as any)?.[row.code];
      const dataDict = s?.Data;
      if (dataDict && typeof dataDict === 'object') {
        for (const k of Object.keys(dataDict)) {
          if (String(k) > latest) latest = String(k);
        }
      }
    }
    if (latest) {
      row.latestPeriod = latest;
      out.push(row);
    }
  }
  return out;
}

function cellValue(col: CompareColumn, code: string, period: string): unknown {
  if (col.error) return null;
  const s = col.metrics?.[code];
  const dataDict = s?.Data;
  if (!dataDict || typeof dataDict !== 'object') return null;
  if (period in dataDict) return dataDict[period];
  // fall back to that column's own latest
  const keys = Object.keys(dataDict);
  if (keys.length === 0) return null;
  const latest = keys.sort().pop()!;
  return dataDict[latest];
}

export function StockComparisonBlock({ data }: { data: BlockData }) {
  const compare = (data.payload as any)?.compare;
  const columns: CompareColumn[] = compare?.columns ?? [];
  const peerCount: number = compare?.peer_count ?? 0;
  const targetId: string = compare?.target_stock_id ?? data.stock_id;

  const rows = useMemo(() => buildRows(columns), [columns]);

  if (columns.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no comparison data</div>;
  }
  if (rows.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no metrics returned</div>;
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2 text-2xs font-mono text-text-muted">
        <Badge tone="info">主 {targetId}</Badge>
        <span>vs {peerCount} 同業</span>
      </div>
      <div className="overflow-auto border border-border-subtle rounded-sm max-h-[640px]">
        <table className="w-full text-2xs font-mono">
          <thead className="sticky top-0 bg-bg-elevated z-10">
            <tr className="text-text-muted uppercase tracking-wider text-[10px]">
              <th className="px-2 py-1.5 text-left border-b border-border-default sticky left-0 bg-bg-elevated min-w-[180px]">
                指標
              </th>
              <th className="px-2 py-1.5 text-right border-b border-border-default min-w-[70px]">
                最新期
              </th>
              {columns.map((c) => (
                <th
                  key={c.stock_id}
                  className={
                    'px-2 py-1.5 text-right border-b border-border-default min-w-[80px] whitespace-nowrap ' +
                    (c.stock_id === targetId ? 'bg-accent-primary/10' : '')
                  }
                >
                  <div className="text-text-primary">{c.name}</div>
                  <div className="text-text-muted text-[9px]">{c.stock_id}</div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {rows.map((r) => (
              <tr key={r.code} className="border-b border-border-subtle hover:bg-bg-hover">
                <td className="px-2 py-1 sticky left-0 bg-bg-surface">
                  <span className="text-text-primary">{r.label}</span>
                  {r.unit && <span className="ml-1 text-text-muted text-[10px]">({r.unit})</span>}
                </td>
                <td className="px-2 py-1 text-right text-text-muted">
                  {periodDisplay(r.latestPeriod)}
                </td>
                {columns.map((c) => (
                  <td
                    key={c.stock_id}
                    className={
                      'px-2 py-1 text-right tabular-nums text-text-secondary ' +
                      (c.stock_id === targetId ? 'bg-accent-primary/5' : '')
                    }
                  >
                    {c.error ? <span className="text-text-disabled">—</span> : fmtValue(cellValue(c, r.code, r.latestPeriod))}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
