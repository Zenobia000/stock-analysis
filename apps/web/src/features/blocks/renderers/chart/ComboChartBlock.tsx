import { useCallback, useMemo, useRef, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import type { BlockData } from '../../../../api/types';
import { SERIES_PALETTE, axisCommon, getEchartsTheme } from '../../../../lib/echartsTheme';
import { periodToDate } from '../../../../lib/period';
import { fmtValue, periodDisplay } from '../../../../lib/format';
import { ChartToolbar, ResetIcon, ToolbarButton } from '../../../../components/ui/ChartToolbar';

/**
 * comboChart — mirrors OLD app/components/combo_chart.py.
 *
 * Shape:
 *   data.data = {
 *     <section>: { ChineseAccount, Order, Child: { <row>: {
 *       ChineseAccount, Order, UnitRef,
 *       Combo: { <series>: { ChineseAccount, Style, UnitRef, PeriodData } },
 *       PeriodData?  // when row is a leaf
 *     }}}
 *   }
 *
 * Render:
 *   - per section: h6 title + compact table (last N=8 periods × rows)
 *   - per row: expandable inline trend chart from its series
 */

const RECENT_N = 8;

interface ComboSeries {
  name: string;
  style: string;
  unit: string;
  data: Record<string, unknown>;
}

interface ComboRow {
  key: string;
  name: string;
  unit: string;
  order: number;
  series: ComboSeries[];
}

interface ComboSection {
  key: string;
  title: string;
  order: number;
  rows: ComboRow[];
  recentPeriods: string[];
}

function extractSeries(row: any): ComboSeries[] {
  if (!row || typeof row !== 'object') return [];
  const combo = row.Combo;
  if (combo && typeof combo === 'object') {
    const out: ComboSeries[] = [];
    for (const [sk, sv] of Object.entries(combo as Record<string, any>)) {
      if (!sv || typeof sv !== 'object') continue;
      const pd = sv.PeriodData ?? sv.Data;
      if (!pd || typeof pd !== 'object') continue;
      out.push({
        name: sv.ChineseAccount ?? sk,
        style: String(sv.Style ?? 'line'),
        unit: String(sv.UnitRef ?? '').replace(/[()]/g, '').trim(),
        data: pd,
      });
    }
    return out;
  }
  const pd = row.PeriodData ?? row.Data;
  if (pd && typeof pd === 'object') {
    return [{
      name: row.ChineseAccount ?? 'value',
      style: String(row.Style ?? 'column'),
      unit: String(row.UnitRef ?? '').replace(/[()]/g, '').trim(),
      data: pd,
    }];
  }
  return [];
}

function parseSections(data: BlockData): { sections: ComboSection[]; note: string } {
  const top = (data.payload as any)?.data;
  const rawSections = top?.data;
  if (!rawSections || typeof rawSections !== 'object') return { sections: [], note: '' };

  const sections: ComboSection[] = [];
  for (const [secKey, sec] of Object.entries(rawSections as Record<string, any>)) {
    if (!sec || typeof sec !== 'object') continue;
    const children = sec.Child;
    if (!children || typeof children !== 'object') continue;

    const rows: ComboRow[] = [];
    for (const [rk, raw] of Object.entries(children as Record<string, any>)) {
      if (!raw || typeof raw !== 'object') continue;
      rows.push({
        key: rk,
        name: raw.ChineseAccount ?? raw.EnglishAccount ?? rk,
        unit: String(raw.UnitRef ?? '').replace(/[()]/g, '').trim(),
        order: Number(raw.Order ?? 0),
        series: extractSeries(raw),
      });
    }
    rows.sort((a, b) => a.order - b.order);

    const periodSet = new Set<string>();
    for (const r of rows) for (const s of r.series) for (const k of Object.keys(s.data)) periodSet.add(k);
    const recentPeriods = [...periodSet].sort().reverse().slice(0, RECENT_N);

    sections.push({
      key: secKey,
      title: sec.ChineseAccount ?? secKey,
      order: Number(sec.Order ?? 0),
      rows,
      recentPeriods,
    });
  }
  sections.sort((a, b) => a.order - b.order);
  return { sections, note: String(top?.Note ?? top?.note ?? '').trim() };
}

function buildOption(row: ComboRow): EChartsOption {
  const theme = getEchartsTheme();
  const series = row.series;
  if (series.length === 0) return { backgroundColor: 'transparent' };

  const units = new Set<string>();
  for (const s of series) if (s.unit) units.add(s.unit);
  const primaryUnit = series.find((s) => s.unit)?.unit ?? '';
  const hasSecondary = units.size > 1;
  const secondaryUnit = [...units].filter((u) => u !== primaryUnit).sort().join(', ');

  const yAxis: any[] = [{
    type: 'value', position: 'left', name: primaryUnit,
    nameTextStyle: { color: theme.textMuted, fontSize: 9 },
    ...axisCommon(theme), scale: true,
  }];
  if (hasSecondary) {
    yAxis.push({
      type: 'value', position: 'right', name: secondaryUnit,
      nameTextStyle: { color: theme.textMuted, fontSize: 9 },
      ...axisCommon(theme), splitLine: { show: false }, scale: true,
    });
  }

  return {
    backgroundColor: 'transparent',
    animation: false,
    color: SERIES_PALETTE,
    grid: { left: 50, right: hasSecondary ? 50 : 12, top: 16, bottom: 28, containLabel: false },
    legend: {
      type: 'scroll', bottom: 0,
      textStyle: { color: theme.text, fontSize: 10, fontFamily: 'Inter, sans-serif' },
      itemWidth: 14, itemHeight: 6, inactiveColor: theme.textMuted,
    },
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'cross', crossStyle: { color: theme.crosshair, opacity: 0.6 }, lineStyle: { color: theme.crosshair, opacity: 0.6 } },
      backgroundColor: theme.surface, borderColor: theme.borderStrong,
      textStyle: { color: theme.text, fontSize: 10, fontFamily: 'JetBrains Mono, monospace' },
    },
    xAxis: { type: 'time', ...axisCommon(theme) },
    yAxis,
    series: series.map((s) => {
      const points: Array<[string, number]> = [];
      for (const [period, value] of Object.entries(s.data)) {
        const d = periodToDate(period);
        const v = typeof value === 'number' ? value : parseFloat(value as string);
        if (d && Number.isFinite(v)) points.push([d.toISOString(), v]);
      }
      points.sort((a, b) => a[0].localeCompare(b[0]));
      const label = s.unit ? `${s.name} (${s.unit})` : s.name;
      const yIdx = hasSecondary && s.unit && s.unit !== primaryUnit ? 1 : 0;
      const isBar = s.style === 'column' || s.style === 'bar';
      if (isBar) {
        return { name: label, type: 'bar' as const, yAxisIndex: yIdx, data: points, barMaxWidth: 14 };
      }
      return {
        name: label,
        type: 'line' as const,
        yAxisIndex: yIdx,
        data: points,
        showSymbol: false,
        smooth: s.style === 'spline' || s.style === 'areaspline',
        lineStyle: { width: 1.3 },
        areaStyle: s.style === 'area' || s.style === 'areaspline' ? { opacity: 0.18 } : undefined,
      };
    }),
  };
}

function RowDisplay({ row, periods }: { row: ComboRow; periods: string[] }) {
  const [open, setOpen] = useState(false);
  const headline = row.series[0]?.data ?? {};
  const chartRef = useRef<any>(null);
  const resetView = useCallback(() => {
    const inst = chartRef.current?.getEchartsInstance?.();
    inst?.dispatchAction?.({ type: 'dataZoom', start: 0, end: 100 });
  }, []);
  return (
    <>
      <tr className="border-b border-border-subtle hover:bg-bg-hover">
        <td className="px-2 py-1 sticky left-0 bg-bg-surface min-w-[180px]">
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            className="flex items-center gap-1 text-xs text-text-primary hover:text-accent-primary"
          >
            <span className="text-text-muted">{open ? '▾' : '▸'}</span>
            <span>{row.name}</span>
            {row.unit && <span className="text-text-muted text-2xs">({row.unit})</span>}
          </button>
        </td>
        {periods.map((p) => (
          <td key={p} className="px-2 py-1 text-right font-mono tabular-nums text-text-secondary">
            {fmtValue((headline as Record<string, unknown>)[p])}
          </td>
        ))}
      </tr>
      {open && (
        <tr>
          <td colSpan={periods.length + 1} className="p-0 border-b border-border-subtle">
            <div className="relative h-[220px] bg-bg-base">
              <ReactECharts
                ref={chartRef}
                option={buildOption(row)}
                style={{ height: '100%', width: '100%' }}
                notMerge
                opts={{ renderer: 'canvas' }}
              />
              <ChartToolbar>
                <ToolbarButton onClick={resetView} title="重置視圖">
                  <ResetIcon />
                </ToolbarButton>
              </ChartToolbar>
            </div>
          </td>
        </tr>
      )}
    </>
  );
}

export function ComboChartBlock({ data }: { data: BlockData }) {
  const { sections, note } = useMemo(() => parseSections(data), [data]);
  if (sections.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no comboChart sections</div>;
  }

  return (
    <div className="flex flex-col gap-3">
      {sections.map((sec) => (
        <div key={sec.key}>
          <h6 className="text-xs font-semibold text-accent-primary uppercase tracking-wider mb-1.5">
            {sec.title}
          </h6>
          {sec.rows.length === 0 ? (
            <div className="text-2xs text-text-muted">(無項目)</div>
          ) : (
            <div className="overflow-auto border border-border-subtle rounded-sm max-h-[480px]">
              <table className="w-full text-2xs font-mono">
                <thead className="sticky top-0 bg-bg-elevated z-10">
                  <tr className="text-text-muted uppercase tracking-wider text-[10px]">
                    <th className="px-2 py-1.5 text-left border-b border-border-default sticky left-0 bg-bg-elevated min-w-[180px]">
                      項目
                    </th>
                    {sec.recentPeriods.map((p) => (
                      <th key={p} className="px-2 py-1.5 text-right border-b border-border-default whitespace-nowrap">
                        {periodDisplay(p)}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {sec.rows.map((r) => (
                    <RowDisplay key={r.key} row={r} periods={sec.recentPeriods} />
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      ))}
      {note && <div className="text-2xs text-text-muted leading-snug mt-1">{note}</div>}
    </div>
  );
}
