import { useCallback, useMemo, useRef, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import { SERIES_PALETTE, axisCommon, getEchartsTheme } from '../../../../lib/echartsTheme';
import { periodToDate } from '../../../../lib/period';
import { ChartToolbar, ResetIcon, ToolbarButton } from '../../../../components/ui/ChartToolbar';
import type { BlockData } from '../../../../api/types';
import { HeatmapBlock } from './HeatmapBlock';

/** Plotly Style → ECharts kind. Mirrors OLD chart.py STYLE_MAP. */
type EchartsKind = 'line' | 'area' | 'bar' | 'scatter';
const STYLE_MAP: Record<string, EchartsKind> = {
  line:        'line',
  spline:      'line',
  areaspline:  'area',
  area:        'area',
  column:      'bar',
  bar:         'bar',
  scatter:     'scatter',
  Display:     'line',
};

interface Series {
  code: string;
  label: string;
  english: string;
  unit: string;
  style: string;
  kind: EchartsKind;
  order: number;
  explanation: string;
  /** Time-series entries (used when axisMode='time'). */
  data: Array<[Date, number]>;
  /** Categorical entries (used when axisMode='category'). Preserves insertion order. */
  catData: Array<[string, number]>;
}

interface ParseResult {
  series: Series[];
  note: string;
  axisMode: 'time' | 'category';
  /** Union of all category labels in original insertion order. */
  categories: string[];
}

function parseSeries(data: BlockData): ParseResult {
  const top = (data.payload as any)?.data;
  if (!top) return { series: [], note: '', axisMode: 'time', categories: [] };

  const main = (top.data ?? {}) as Record<string, any>;
  const display = (top.display ?? {}) as Record<string, any>;
  const note: string = top.Note ?? top.note ?? '';

  const allSeries: Series[] = [];
  const allCategories: string[] = [];
  const catSeen = new Set<string>();
  let anyTime = false;
  let anyCategorical = false;

  for (const [code, raw] of Object.entries({ ...main, ...display })) {
    if (!raw || typeof raw !== 'object') continue;
    // Series payload uses one of: Data (most common), PeriodData (quarterly),
    // YearData (annual). Prefer the most granular one available.
    const dataDict = raw.Data ?? raw.PeriodData ?? raw.YearData;
    if (!dataDict || typeof dataDict !== 'object') continue;

    // Try date parse first. If at least one key parses we treat the series as time-series.
    const timeEntries: Array<[Date, number]> = [];
    const catEntries: Array<[string, number]> = [];
    let timeCount = 0;
    let totalCount = 0;
    for (const [period, value] of Object.entries(dataDict)) {
      const v = typeof value === 'number' ? value : parseFloat(value as string);
      if (!Number.isFinite(v)) continue;
      totalCount++;
      const d = periodToDate(period);
      if (d) {
        timeEntries.push([d, v]);
        timeCount++;
      } else {
        catEntries.push([String(period), v]);
        if (!catSeen.has(String(period))) {
          catSeen.add(String(period));
          allCategories.push(String(period));
        }
      }
    }
    if (totalCount === 0) continue;

    // Heuristic: if >50% of keys parsed as date → time-series. Otherwise categorical.
    const isTimeSeries = timeCount * 2 >= totalCount;
    if (isTimeSeries) anyTime = true;
    else anyCategorical = true;

    if (isTimeSeries) timeEntries.sort((a, b) => a[0].getTime() - b[0].getTime());

    const style = String(raw.Style ?? 'line');
    const unit = String(raw.UnitRef ?? '').replace(/[()]/g, '').trim();
    allSeries.push({
      code,
      label: raw.ChineseAccount ?? raw.EnglishAccount ?? data.label_map[code] ?? code,
      english: String(raw.EnglishAccount ?? ''),
      unit,
      style,
      kind: STYLE_MAP[style] ?? (isTimeSeries ? 'line' : 'bar'),
      order: Number(raw.Order ?? 999),
      explanation: String(raw.Explanation ?? '').trim(),
      data: timeEntries,
      catData: catEntries,
    });
  }
  allSeries.sort((a, b) => a.order - b.order);

  // Mixed modes → prefer time-series (drop categoricals); pure category → category axis.
  const axisMode: 'time' | 'category' = anyTime ? 'time' : anyCategorical ? 'category' : 'time';
  const filtered = axisMode === 'time'
    ? allSeries.filter((s) => s.data.length > 0)
    : allSeries.filter((s) => s.catData.length > 0);

  return { series: filtered, note, axisMode, categories: allCategories };
}

/** Dual-axis: when there are 2+ distinct units, the first unit is primary, the rest go to a secondary right axis. */
function axisAssignment(series: Series[]): { axisOf: Record<string, number>; primaryUnit: string; secondaryUnit: string } {
  const units = new Set<string>();
  for (const s of series) if (s.unit) units.add(s.unit);
  const needsSecondary = units.size > 1;
  const primaryUnit = series.find((s) => s.unit)?.unit ?? '';

  const axisOf: Record<string, number> = {};
  const secondaryUnits = new Set<string>();
  for (const s of series) {
    const useSecondary = needsSecondary && s.unit !== '' && s.unit !== primaryUnit;
    axisOf[s.code] = useSecondary ? 1 : 0;
    if (useSecondary) secondaryUnits.add(s.unit);
  }
  return {
    axisOf,
    primaryUnit,
    secondaryUnit: [...secondaryUnits].sort().join(', '),
  };
}

export function ChartBlock({ data }: { data: BlockData }) {
  // Delegate to HeatmapBlock for industry treemap heatmaps
  // (SubIndustry_Index_Heatmap / SubIndustry_Revenue_Heatmap).
  const isHeatmap = !!(data.payload as any)?.data?.data?.Ua_Data;
  const { series, note, axisMode, categories } = useMemo(
    () => (isHeatmap ? { series: [], note: '', axisMode: 'time' as const, categories: [] } : parseSeries(data)),
    [data, isHeatmap],
  );
  const [showHints, setShowHints] = useState(false);
  const chartRef = useRef<any>(null);
  if (isHeatmap) return <HeatmapBlock data={data} />;

  // Source returned no series at all (empty list/dict / no Data fields) —
  // this is upstream-empty, not a bug. Show a compact "no data" line, not a giant blank chart.
  if (series.length === 0) {
    const rawInner = (data.payload as any)?.data?.data;
    const isUpstreamEmpty =
      rawInner == null ||
      (Array.isArray(rawInner) && rawInner.length === 0) ||
      (typeof rawInner === 'object' && Object.keys(rawInner).length === 0);
    return (
      <div className="text-2xs font-mono text-text-muted py-2">
        {isUpstreamEmpty ? '來源無資料 (upstream returned empty)' : 'no series matched'}
      </div>
    );
  }

  const resetView = useCallback(() => {
    const instance = chartRef.current?.getEchartsInstance?.();
    if (!instance) return;
    instance.dispatchAction({ type: 'dataZoom', start: 0, end: 100 });
  }, []);

  const option = useMemo<EChartsOption>(() => {
    const theme = getEchartsTheme();
    if (series.length === 0) {
      return {
        backgroundColor: 'transparent',
        title: { text: 'no data', textStyle: { color: theme.textMuted, fontSize: 12 } },
      };
    }
    const { axisOf, primaryUnit, secondaryUnit } = axisAssignment(series);
    const hasSecondary = secondaryUnit !== '';

    const yAxis: any[] = [
      {
        type: 'value',
        position: 'left',
        name: primaryUnit,
        nameTextStyle: { color: theme.textMuted, fontSize: 10 },
        ...axisCommon(theme),
        scale: true,
      },
    ];
    if (hasSecondary) {
      yAxis.push({
        type: 'value',
        position: 'right',
        name: secondaryUnit,
        nameTextStyle: { color: theme.textMuted, fontSize: 10 },
        ...axisCommon(theme),
        splitLine: { show: false },
        scale: true,
      });
    }

    return {
      backgroundColor: 'transparent',
      animation: false,
      color: SERIES_PALETTE,
      grid: { left: 50, right: hasSecondary ? 56 : 16, top: 28, bottom: 50, containLabel: false },
      legend: {
        type: 'scroll',
        bottom: 24,
        textStyle: { color: theme.text, fontSize: 10, fontFamily: 'Inter, sans-serif' },
        itemWidth: 14,
        itemHeight: 6,
        pageIconColor: theme.textMuted,
        pageTextStyle: { color: theme.textMuted },
        inactiveColor: theme.textMuted,
      },
      tooltip: {
        trigger: 'axis',
        axisPointer: {
          type: 'cross',
          crossStyle: { color: theme.crosshair, type: 'dashed', opacity: 0.6 },
          lineStyle: { color: theme.crosshair, opacity: 0.6 },
        },
        backgroundColor: theme.surface,
        borderColor: theme.borderStrong,
        textStyle: { color: theme.text, fontSize: 11, fontFamily: 'JetBrains Mono, monospace' },
        padding: [6, 10],
      },
      xAxis: axisMode === 'time'
        ? { type: 'time', ...axisCommon(theme) }
        : { type: 'category', data: categories, ...axisCommon(theme), axisLabel: { ...axisCommon(theme).axisLabel, interval: 0, rotate: categories.length > 6 ? 30 : 0 } },
      yAxis,
      dataZoom: axisMode === 'time'
        ? [
            { type: 'inside', start: 0, end: 100, zoomOnMouseWheel: true, moveOnMouseMove: true, moveOnMouseWheel: false },
            {
              type: 'slider',
              height: 14,
              bottom: 4,
              start: 0,
              end: 100,
              borderColor: theme.grid,
              backgroundColor: theme.bg,
              fillerColor: theme.accent + '22',
              handleStyle: { color: theme.accent, borderColor: theme.accent },
              moveHandleStyle: { color: theme.accent },
              textStyle: { color: theme.textMuted, fontSize: 9 },
              dataBackground: { lineStyle: { color: theme.grid }, areaStyle: { color: theme.grid } },
              selectedDataBackground: {
                lineStyle: { color: theme.accent, opacity: 0.6 },
                areaStyle: { color: theme.accent, opacity: 0.15 },
              },
            },
          ]
        : undefined,
      series: series.map((s) => {
        const labelWithUnit = s.unit ? `${s.label} (${s.unit})` : s.label;
        const yAxisIndex = axisOf[s.code];

        if (axisMode === 'category') {
          // Categorical: align values to global categories[] order.
          const valueMap = new Map(s.catData);
          const seriesData = categories.map((c) => {
            const v = valueMap.get(c);
            return v == null ? null : v;
          });
          if (s.kind === 'bar') {
            return {
              name: labelWithUnit, type: 'bar' as const, yAxisIndex,
              data: seriesData, barMaxWidth: 28,
              label: { show: true, position: 'top', color: theme.textMuted, fontSize: 10, fontFamily: 'JetBrains Mono, monospace' },
              emphasis: { focus: 'series' as const },
            };
          }
          if (s.kind === 'scatter') {
            return {
              name: labelWithUnit, type: 'scatter' as const, yAxisIndex,
              data: seriesData, symbolSize: 8,
            };
          }
          return {
            name: labelWithUnit, type: 'line' as const, yAxisIndex,
            data: seriesData, showSymbol: true, symbolSize: 6, smooth: false,
            lineStyle: { width: 1.4 },
            areaStyle: s.kind === 'area' ? { opacity: 0.18 } : undefined,
          };
        }

        // time-series path
        const seriesData = s.data.map(([d, v]) => [d.toISOString(), v]);

        if (s.kind === 'bar') {
          return {
            name: labelWithUnit, type: 'bar' as const, yAxisIndex,
            data: seriesData, barMaxWidth: 16,
            emphasis: { focus: 'series' as const },
          };
        }
        if (s.kind === 'scatter') {
          return {
            name: labelWithUnit, type: 'scatter' as const, yAxisIndex,
            data: seriesData, symbolSize: 5,
            emphasis: { focus: 'series' as const },
          };
        }
        return {
          name: labelWithUnit, type: 'line' as const, yAxisIndex,
          data: seriesData, showSymbol: false,
          smooth: s.style === 'spline' || s.style === 'areaspline',
          lineStyle: { width: 1.4 },
          areaStyle: s.kind === 'area' ? { opacity: 0.18 } : undefined,
          emphasis: { focus: 'series' as const, lineStyle: { width: 2 } },
        };
      }),
    };
  }, [series]);

  const hintCount = series.filter((s) => s.explanation || s.english).length;

  return (
    <div className="flex flex-col">
      <div className="relative h-[340px] w-full">
        <ReactECharts
          ref={chartRef}
          option={option}
          style={{ height: '100%', width: '100%' }}
          notMerge
          lazyUpdate
          opts={{ renderer: 'canvas' }}
        />
        <ChartToolbar>
          <ToolbarButton onClick={resetView} title="重置視圖">
            <ResetIcon />
          </ToolbarButton>
        </ChartToolbar>
      </div>
      {(hintCount > 0 || note) && (
        <div className="mt-2 text-2xs">
          {hintCount > 0 && (
            <button
              type="button"
              onClick={() => setShowHints((v) => !v)}
              className="text-text-muted hover:text-text-secondary uppercase tracking-wider font-mono"
            >
              {showHints ? '▾' : '▸'} 欄位說明 ({hintCount})
            </button>
          )}
          {showHints && (
            <ul className="mt-1 space-y-1 text-text-secondary leading-snug">
              {series.filter((s) => s.explanation || s.english).map((s) => (
                <li key={s.code} className="border-l-2 border-border-default pl-2">
                  <span className="text-text-primary font-medium">{s.label}</span>
                  {s.english && (
                    <code className="ml-1 text-text-muted font-mono">{s.english}</code>
                  )}
                  {s.unit && (
                    <span className="ml-1 px-1 bg-bg-elevated text-text-muted rounded-sm">
                      {s.unit}
                    </span>
                  )}
                  {s.explanation && (
                    <div className="text-text-muted mt-0.5">{s.explanation}</div>
                  )}
                </li>
              ))}
            </ul>
          )}
          {note && (
            <div className="mt-2 text-text-muted leading-snug">{note}</div>
          )}
        </div>
      )}
    </div>
  );
}
