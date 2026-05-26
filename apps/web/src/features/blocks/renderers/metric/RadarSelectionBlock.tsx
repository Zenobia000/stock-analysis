import { useMemo } from 'react';
import type { BlockData } from '../../../../api/types';
import { Badge } from '../../../../components/ui/Badge';
import { fmtValue } from '../../../../lib/format';

/**
 * radarSelection — read-only mirror of OLD app/components/radar.py.
 * Tuning sliders deferred to P2; this view fetches API default params,
 * shows the hit table (column_title for labels) and surfaces tunable dimensions.
 */

const MAX_ROWS = 200;

function colOrder(top: any): string[] {
  const ct = top?.column_title;
  if (!Array.isArray(ct)) {
    const body = top?.data;
    if (Array.isArray(body) && body[0] && typeof body[0] === 'object') {
      return Object.keys(body[0]);
    }
    return [];
  }
  const order: string[] = [];
  const seen = new Set<string>();
  for (const item of ct) {
    if (item && typeof item === 'object') {
      for (const k of Object.keys(item)) {
        if (!seen.has(k)) {
          order.push(k);
          seen.add(k);
        }
      }
    }
  }
  return order;
}

export function RadarSelectionBlock({ data }: { data: BlockData }) {
  const top = (data.payload as any)?.data ?? {};
  const body: any[] = Array.isArray(top.data) ? top.data : [];
  const dropdown: any[] = Array.isArray(top.dropdown) ? top.dropdown : [];
  const score = top.score;
  const cols = useMemo(() => colOrder(top), [top]);
  const labelMap: Record<string, string> = data.label_map ?? {};

  const headers = cols.map((c) => labelMap[c] ?? c);
  const hits = body.slice(0, MAX_ROWS);

  return (
    <div className="flex flex-col gap-2">
      <div className="flex flex-wrap items-center gap-1.5 text-2xs font-mono">
        {score != null && score !== '' && !(Array.isArray(score) && score.length === 0) && (
          <Badge tone="info">分數門檻: {Array.isArray(score) ? score.join('/') : String(score)}</Badge>
        )}
        <Badge tone={body.length > 0 ? 'up' : 'muted'}>{body.length} 檔命中</Badge>
        <span className="text-text-muted ml-1">read-only(P1)</span>
      </div>

      {dropdown.length > 0 && (
        <details className="text-2xs">
          <summary className="text-text-muted hover:text-text-secondary uppercase tracking-wider font-mono cursor-pointer">
            ▸ 可調維度 ({dropdown.length})
          </summary>
          <div className="mt-1.5 flex flex-wrap gap-1">
            {dropdown.slice(0, 24).map((d, i) => {
              const label = (d && typeof d === 'object' ? d.title ?? d.label : String(d)) ?? '';
              return (
                <span
                  key={i}
                  className="bg-bg-elevated text-text-secondary border border-border-subtle rounded-sm px-1.5 py-0.5 text-[10px]"
                >
                  {label}
                </span>
              );
            })}
            {dropdown.length > 24 && (
              <span className="text-text-disabled text-[10px]">+{dropdown.length - 24} more</span>
            )}
          </div>
        </details>
      )}

      <div className="overflow-auto border border-border-subtle rounded-sm max-h-[480px]">
        <table className="w-full text-2xs font-mono">
          <thead className="sticky top-0 bg-bg-elevated z-10">
            <tr className="text-text-muted uppercase tracking-wider text-[10px]">
              {headers.map((h, i) => (
                <th
                  key={i}
                  className="px-2 py-1.5 text-right border-b border-border-default whitespace-nowrap"
                >
                  {h}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {hits.length === 0 ? (
              <tr>
                <td colSpan={Math.max(headers.length, 1)} className="px-2 py-4 text-center text-text-muted">
                  (目前無命中個股)
                </td>
              </tr>
            ) : (
              hits.map((row, i) => (
                <tr key={i} className="border-b border-border-subtle hover:bg-bg-hover">
                  {cols.map((c) => (
                    <td key={c} className="px-2 py-1 text-right text-text-secondary">
                      {fmtValue(row?.[c])}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
      {body.length > MAX_ROWS && (
        <div className="text-2xs text-text-muted">顯示前 {MAX_ROWS} / {body.length} 檔</div>
      )}
      <div className="text-2xs text-text-disabled italic mt-1">
        條件套用 API 預設;互動式調整留待 P2
      </div>
    </div>
  );
}
