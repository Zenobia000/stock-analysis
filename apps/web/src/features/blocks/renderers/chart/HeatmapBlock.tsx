import { useCallback, useMemo, useRef, useState } from 'react';
import ReactECharts from 'echarts-for-react';
import type { EChartsOption } from 'echarts';
import type { BlockData } from '../../../../api/types';
import { getEchartsTheme } from '../../../../lib/echartsTheme';
import { ChartToolbar, ResetIcon, ToolbarButton } from '../../../../components/ui/ChartToolbar';

/**
 * Industry treemap heatmap — used by SubIndustry_Index_Heatmap and
 * SubIndustry_Revenue_Heatmap (tab 6 _twfundamental).
 *
 * Payload shape:
 *   payload.data.data.Ua_Data = {
 *     Style: ...,
 *     Data: {
 *       color_1M: [ {id, name, value, color_1M, parent?}, ... ],
 *       color_3M: [...],
 *       ...
 *     }
 *   }
 *
 * Each item has id + optional `parent` (industry → stocks). value is market-cap
 * (or revenue depending on block); color_<TF> is the % change for that timeframe.
 */

interface Item {
  id: string;
  parent?: string;
  name: string;
  value: number;
  color: number;
}

interface ParsedHeatmap {
  timeframes: string[]; // e.g. ['color_1D', 'color_1M', 'color_3M', ...]
  itemsByTimeframe: Record<string, Item[]>;
}

function parse(data: BlockData): ParsedHeatmap {
  const ua = (data.payload as any)?.data?.data?.Ua_Data;
  if (!ua || typeof ua !== 'object') return { timeframes: [], itemsByTimeframe: {} };
  const dataDict = ua.Data;
  if (!dataDict || typeof dataDict !== 'object') return { timeframes: [], itemsByTimeframe: {} };

  const itemsByTimeframe: Record<string, Item[]> = {};
  const timeframes: string[] = [];

  for (const [tf, list] of Object.entries(dataDict as Record<string, any>)) {
    if (!Array.isArray(list)) continue;
    timeframes.push(tf);
    itemsByTimeframe[tf] = list.map((r) => ({
      id: String(r.id),
      parent: r.parent,
      name: String(r.name ?? r.id),
      value: Number(r.value) || 0,
      color: Number(r[tf] ?? r.color ?? 0),
    }));
  }

  return { timeframes, itemsByTimeframe };
}

/** Build ECharts treemap data: nest children under parent. */
function buildTree(items: Item[]) {
  const byId: Record<string, any> = {};
  const roots: any[] = [];
  for (const it of items) {
    const node = {
      id: it.id,
      name: it.name,
      value: [it.value, it.color],
      itemStyle: {
        color: pickColor(it.color),
        borderColor: '#0F1419',
        borderWidth: 1,
        gapWidth: 1,
      },
      label: {
        show: true,
        formatter: () => `${it.name}\n{small|${(it.color >= 0 ? '+' : '')}${it.color.toFixed(2)}%}`,
        rich: {
          small: { fontSize: 9, color: 'rgba(255,255,255,0.85)' },
        },
        fontSize: 11,
        color: '#fff',
        textShadowBlur: 2,
        textShadowColor: 'rgba(0,0,0,0.4)',
      },
    };
    byId[it.id] = node;
  }
  for (const it of items) {
    const node = byId[it.id];
    if (it.parent && byId[it.parent]) {
      const parent = byId[it.parent];
      parent.children ||= [];
      parent.children.push(node);
    } else {
      roots.push(node);
    }
  }
  return roots;
}

/** Pick a colour for a % change. -10%~+10% mapped to red-green gradient (台股紅漲綠跌). */
function pickColor(pct: number): string {
  const v = Math.max(-10, Math.min(10, pct));
  if (v > 0) {
    // green (down) → red (up); but 0~+10 → grey → red
    const alpha = Math.min(1, Math.abs(v) / 10);
    return `rgba(239, 83, 80, ${0.35 + alpha * 0.55})`;
  }
  if (v < 0) {
    const alpha = Math.min(1, Math.abs(v) / 10);
    return `rgba(38, 166, 154, ${0.35 + alpha * 0.55})`;
  }
  return 'rgba(120,120,120,0.5)';
}

const TIMEFRAME_LABEL: Record<string, string> = {
  color_1D: '1日',
  color_1W: '1週',
  color_1M: '1月',
  color_3M: '3月',
  color_6M: '6月',
  color_1Y: '1年',
  color_YTD: 'YTD',
};

export function HeatmapBlock({ data }: { data: BlockData }) {
  const { timeframes, itemsByTimeframe } = useMemo(() => parse(data), [data]);
  const [tf, setTf] = useState<string>(() => timeframes[0] ?? '');
  const chartRef = useRef<any>(null);

  const resetView = useCallback(() => {
    const inst = chartRef.current?.getEchartsInstance?.();
    inst?.dispatchAction?.({ type: 'restore' });
  }, []);

  const option = useMemo<EChartsOption>(() => {
    const theme = getEchartsTheme();
    void theme;  // reserved for future styling refinements
    const items = itemsByTimeframe[tf] ?? [];
    const tree = buildTree(items);
    return {
      backgroundColor: 'transparent',
      animation: false,
      tooltip: {
        formatter: (p: any) => {
          const v = p.value;
          const value = Array.isArray(v) ? v[0] : v;
          const color = Array.isArray(v) ? v[1] : 0;
          return `<div style="font-family:JetBrains Mono">
            <b>${p.name}</b><br/>
            市值/規模: ${value.toLocaleString()}<br/>
            漲跌: ${color >= 0 ? '+' : ''}${color.toFixed(2)}%
          </div>`;
        },
        backgroundColor: theme.surface,
        borderColor: theme.borderStrong,
        textStyle: { color: theme.text, fontSize: 11 },
        padding: [6, 10],
      },
      series: [{
        type: 'treemap',
        data: tree,
        roam: false,
        nodeClick: 'zoomToNode',
        breadcrumb: { show: true, top: 4, itemStyle: { color: theme.surface, borderColor: theme.grid, textStyle: { color: theme.text, fontSize: 10 } } },
        upperLabel: { show: true, height: 18, color: theme.text, fontSize: 10, fontWeight: 'bold' },
        levels: [
          { itemStyle: { gapWidth: 2, borderColor: theme.bg } },
          { itemStyle: { gapWidth: 1, borderColor: theme.bg } },
        ],
      } as any],
    };
  }, [tf, itemsByTimeframe]);

  if (timeframes.length === 0) {
    return <div className="text-2xs text-text-muted py-2">no heatmap data</div>;
  }

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-1">
        {timeframes.map((t) => (
          <button
            key={t}
            onClick={() => setTf(t)}
            className={
              'px-2 py-0.5 text-2xs uppercase tracking-wider font-mono rounded-sm transition-colors ' +
              (t === tf
                ? 'bg-accent-primary/20 text-accent-primary'
                : 'bg-bg-elevated text-text-secondary hover:bg-bg-hover')
            }
          >
            {TIMEFRAME_LABEL[t] ?? t.replace('color_', '')}
          </button>
        ))}
      </div>
      <div className="relative h-[520px] w-full">
        <ReactECharts
          ref={chartRef}
          option={option}
          style={{ height: '100%', width: '100%' }}
          notMerge
          opts={{ renderer: 'canvas' }}
        />
        <ChartToolbar>
          <ToolbarButton onClick={resetView} title="重置縮放">
            <ResetIcon />
          </ToolbarButton>
        </ChartToolbar>
      </div>
    </div>
  );
}
