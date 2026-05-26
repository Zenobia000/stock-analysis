import type { BlockData } from '../../../../api/types';
import { fmtValue, periodDisplay } from '../../../../lib/format';

interface ScoreItem {
  code: string;
  label: string;
  value: unknown;
  period?: string;
  unit: string;
  explanation?: string;
  order: number;
}

function extract(data: BlockData): ScoreItem[] {
  const inner = (data.payload as any)?.data?.data;
  if (!inner || typeof inner !== 'object') return [];

  const items: ScoreItem[] = Object.entries(inner).map(([code, raw]: [string, any]) => {
    let value: unknown = null;
    let period: string | undefined;
    if (raw && typeof raw === 'object') {
      const D = raw.Data;
      if (D && typeof D === 'object' && !Array.isArray(D)) {
        const keys = Object.keys(D).sort();
        if (keys.length) {
          const last = keys[keys.length - 1];
          value = D[last];
          period = last;
        }
      } else if (D !== undefined) {
        // scalar Data (number/string/null)
        value = D;
      } else if ('Value' in raw) {
        value = raw.Value;
        period = raw.Period;
      } else if ('value' in raw) {
        value = raw.value;
        period = raw.period;
      }
    } else if (raw != null && (typeof raw === 'number' || typeof raw === 'string')) {
      value = raw;
    }
    return {
      code,
      label: raw?.ChineseAccount ?? raw?.EnglishAccount ?? data.label_map[code] ?? code,
      value,
      period,
      unit: String(raw?.UnitRef ?? '').replace(/[()]/g, '').trim(),
      explanation: raw?.Explanation ? String(raw.Explanation).trim() : undefined,
      order: Number(raw?.Order ?? 999),
    };
  });
  items.sort((a, b) => a.order - b.order);
  return items;
}

export function ScoreBlock({ data }: { data: BlockData }) {
  const items = extract(data);
  if (items.length === 0) {
    return <div className="text-2xs text-text-muted">no score data</div>;
  }
  return (
    <div className="grid grid-cols-2 md:grid-cols-3 gap-2">
      {items.map((it) => (
        <div
          key={it.code}
          className="group relative bg-bg-elevated border border-border-subtle rounded-sm px-2.5 py-2 hover:border-border-strong transition-colors"
        >
          <div className="text-[10px] uppercase tracking-wider text-text-muted truncate">
            {it.label}
            {it.unit && <span className="ml-1 text-text-disabled">({it.unit})</span>}
          </div>
          <div className="mt-1 flex items-baseline gap-1.5">
            <div className="font-mono text-base text-text-primary tabular-nums">
              {fmtValue(it.value)}
            </div>
            {it.period && (
              <div className="text-2xs text-text-muted font-mono">
                {periodDisplay(it.period)}
              </div>
            )}
          </div>
          {it.explanation && (
            <div className="absolute left-0 right-0 top-full mt-1 z-20 hidden group-hover:block bg-bg-elevated border border-border-strong rounded-sm p-2 text-2xs text-text-secondary leading-snug shadow-lg pointer-events-none">
              {it.explanation}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
