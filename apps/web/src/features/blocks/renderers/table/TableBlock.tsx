import { useMemo, useState } from 'react';
import type { BlockData } from '../../../../api/types';
import { fmtValue, isUrl } from '../../../../lib/format';

/**
 * Generic table renderer.
 * Supports dataTable / table / filterTable2 / industryEventLabel
 * — auto-detects row-major (list of dicts) vs column-major (dict of dicts).
 */
export function TableBlock({ data, withFilter = false }: { data: BlockData; withFilter?: boolean }) {
  const { columns, rows, columnLabel } = useMemo(() => parse(data), [data]);
  const [filter, setFilter] = useState('');

  const filtered = useMemo(() => {
    if (!withFilter || !filter.trim()) return rows;
    const q = filter.trim().toLowerCase();
    return rows.filter((r) =>
      columns.some((c) => String(r[c] ?? '').toLowerCase().includes(q)),
    );
  }, [rows, columns, filter, withFilter]);

  const limited = filtered.slice(0, 500);

  if (columns.length === 0 || rows.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no rows</div>;
  }

  return (
    <div className="flex flex-col gap-2">
      {withFilter && (
        <input
          type="text"
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          placeholder="篩選…"
          className="w-full max-w-[260px] px-2 py-1 rounded-sm bg-bg-base border border-border-default text-text-primary font-mono text-xs focus:outline-none focus:border-accent-primary"
        />
      )}
      <div className="overflow-auto max-h-[440px] border border-border-subtle rounded-sm">
        <table className="w-full text-2xs font-mono">
          <thead className="sticky top-0 bg-bg-elevated z-10">
            <tr className="text-text-muted uppercase tracking-wider text-[10px]">
              {columns.map((c) => (
                <th key={c} className="px-2 py-1.5 text-left border-b border-border-default">
                  {columnLabel[c] ?? c}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {limited.map((row, i) => (
              <tr key={i} className="border-b border-border-subtle hover:bg-bg-hover">
                {columns.map((c) => {
                  const v = row[c];
                  return (
                    <td key={c} className="px-2 py-1 text-text-secondary whitespace-nowrap">
                      <Cell value={v} />
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      <div className="text-2xs text-text-muted font-mono">
        {filtered.length > 500
          ? `顯示前 500 / ${filtered.length} 列`
          : `${filtered.length} 列`}
        {filter && rows.length !== filtered.length && (
          <span className="ml-2 text-text-disabled">(原 {rows.length} 列)</span>
        )}
      </div>
    </div>
  );
}

function Cell({ value }: { value: unknown }) {
  if (isUrl(value)) {
    return (
      <a
        href={value as string}
        target="_blank"
        rel="noopener noreferrer"
        className="text-accent-primary hover:underline"
      >
        ↗ link
      </a>
    );
  }
  const v = fmtValue(value);
  const isNum = typeof value === 'number' || (typeof value === 'string' && /^-?\d/.test(value.trim()));
  return <span className={isNum ? 'tabular-nums' : ''}>{v}</span>;
}

interface Parsed {
  columns: string[];
  rows: Array<Record<string, unknown>>;
  columnLabel: Record<string, string>;
}

function parse(data: BlockData): Parsed {
  const top = (data.payload as any)?.data;
  if (!top) return { columns: [], rows: [], columnLabel: {} };

  // column_title sometimes is a list of single-key dicts, sometimes a dict
  const columnLabel: Record<string, string> = { ...data.label_map };
  const ct = top.column_title;
  if (Array.isArray(ct)) {
    for (const item of ct) {
      if (item && typeof item === 'object') {
        for (const [k, v] of Object.entries(item)) {
          if (typeof v === 'string' && v) columnLabel[k] = v;
        }
      }
    }
  } else if (ct && typeof ct === 'object') {
    for (const [k, v] of Object.entries(ct)) {
      if (typeof v === 'string' && v) columnLabel[k] = v;
    }
  }

  const inner = top.data;

  // row-major
  if (Array.isArray(inner)) {
    const colSet = new Set<string>();
    for (const r of inner) {
      if (r && typeof r === 'object') {
        for (const k of Object.keys(r)) colSet.add(k);
      }
    }
    // Use column_title order if available (preserves intended sort)
    let columns: string[];
    if (Array.isArray(ct)) {
      const seen = new Set<string>();
      columns = [];
      for (const item of ct) {
        if (item && typeof item === 'object') {
          for (const k of Object.keys(item)) {
            if (colSet.has(k) && !seen.has(k)) {
              columns.push(k);
              seen.add(k);
            }
          }
        }
      }
      for (const k of colSet) if (!seen.has(k)) columns.push(k);
    } else {
      columns = Array.from(colSet);
    }
    return { columns, rows: inner as any, columnLabel };
  }

  // column-major: { code1: {p1: v1, p2: v2}, code2: {...} }
  if (inner && typeof inner === 'object') {
    const codes = Object.keys(inner);
    // Detect if value-of-code is itself a series wrapper
    const sample = inner[codes[0]];
    if (sample && typeof sample === 'object' && 'Data' in sample) {
      // Skip — this is a chart, not a table.
      return { columns: [], rows: [], columnLabel: {} };
    }
    if (sample && typeof sample === 'object') {
      // periods × codes
      const periodSet = new Set<string>();
      for (const code of codes) {
        for (const p of Object.keys(inner[code])) periodSet.add(p);
      }
      const periods = Array.from(periodSet).sort();
      const rows = periods.map((p) => {
        const row: Record<string, unknown> = { period: p };
        for (const code of codes) row[code] = inner[code]?.[p];
        return row;
      });
      const columns = ['period', ...codes];
      columnLabel['period'] = '期別';
      return { columns, rows, columnLabel };
    }
  }
  return { columns: [], rows: [], columnLabel };
}
