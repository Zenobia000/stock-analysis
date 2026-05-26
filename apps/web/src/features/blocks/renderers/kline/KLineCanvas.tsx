import { useCallback, useEffect, useRef } from 'react';
import { ChartToolbar, ToolbarButton, ResetIcon } from '../../../../components/ui/ChartToolbar';
import {
  createChart,
  CrosshairMode,
  LineStyle,
  type IChartApi,
  type ISeriesApi,
  type UTCTimestamp,
  type CandlestickData,
  type HistogramData,
  type LineData,
  type SeriesMarker,
} from 'lightweight-charts';
import { getEchartsTheme } from '../../../../lib/echartsTheme';

export interface OHLCV {
  time: UTCTimestamp;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export type OverlayDash = 'solid' | 'dashed' | 'dotted';

export interface OverlayLine {
  label: string;
  color: string;
  data: Array<{ time: UTCTimestamp; value: number }>;
  dash?: OverlayDash;
  width?: number;
  /** Group key for legend grouping (e.g. "MA" / "TUMD" / "S/R"). */
  group?: string;
  /** When false, the line series is hidden. Default true. */
  visible?: boolean;
  /**
   * Render style:
   *   - 'line'      : continuous line series (default — for MA refline)
   *   - 'priceLine' : horizontal price line at the most recent value + label
   *                   (TUMD 週守 / 月守 / 多攻 / 空守 — matches original uanalyze).
   *   - 'markers'   : sparse dot markers on the candle (event points)
   *   - 'labels'    : markers with text written on the candle
   */
  renderAs?: 'line' | 'priceLine' | 'markers' | 'labels';
  markerPosition?: 'aboveBar' | 'belowBar' | 'inBar';
  markerShape?: 'circle' | 'square' | 'arrowUp' | 'arrowDown';
  markerText?: string;
}

interface Props {
  ohlcv: OHLCV[];
  overlays?: OverlayLine[];
  height?: number;
  showVolume?: boolean;
  title?: string; // shown as overlay legend (top-left)
}

const DASH_MAP: Record<OverlayDash, LineStyle> = {
  solid: LineStyle.Solid,
  dashed: LineStyle.Dashed,
  dotted: LineStyle.Dotted,
};

export function KLineCanvas({ ohlcv, overlays = [], height = 340, showVolume = true, title }: Props) {
  const containerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;
    const t = getEchartsTheme();

    const chart = createChart(containerRef.current, {
      width: containerRef.current.clientWidth,
      height,
      layout: {
        background: { color: 'transparent' },
        textColor: t.text,
        fontSize: 11,
        fontFamily: 'JetBrains Mono, monospace',
      },
      grid: {
        vertLines: { color: t.grid },
        horzLines: { color: t.grid },
      },
      crosshair: {
        mode: CrosshairMode.Magnet,
        vertLine: { color: t.crosshair, width: 1, style: 2 },
        horzLine: { color: t.crosshair, width: 1, style: 2 },
      },
      rightPriceScale: {
        borderColor: t.grid,
        scaleMargins: showVolume ? { top: 0.05, bottom: 0.28 } : { top: 0.05, bottom: 0.05 },
        // Show only price-axis numbers; suppress per-series labels on the right axis.
        entireTextOnly: true,
        textColor: t.textMuted,
      },
      timeScale: { borderColor: t.grid, timeVisible: true, secondsVisible: false, rightOffset: 6 },
      handleScroll: { mouseWheel: true, pressedMouseMove: true, horzTouchDrag: true, vertTouchDrag: false },
      handleScale: { mouseWheel: true, pinch: true, axisPressedMouseMove: true },
    });
    chartRef.current = chart;

    const candle: ISeriesApi<'Candlestick'> = chart.addCandlestickSeries({
      // 台股紅漲綠跌
      upColor: t.up,
      downColor: t.down,
      borderUpColor: t.up,
      borderDownColor: t.down,
      wickUpColor: t.up,
      wickDownColor: t.down,
      priceLineColor: t.accent,
      priceLineVisible: false,
      lastValueVisible: false,
    });

    candle.setData(ohlcv as CandlestickData[]);

    // collect markers from overlays whose renderAs === 'markers'
    const markers: SeriesMarker<UTCTimestamp>[] = [];

    if (showVolume) {
      const volume: ISeriesApi<'Histogram'> = chart.addHistogramSeries({
        priceFormat: { type: 'volume' },
        priceScaleId: 'volume',
        color: t.textMuted,
        priceLineVisible: false,
        lastValueVisible: false,
      });
      chart.priceScale('volume').applyOptions({
        scaleMargins: { top: 0.78, bottom: 0 },
      });
      const volData: HistogramData[] = ohlcv.map((c) => ({
        time: c.time,
        value: c.volume,
        color: c.close >= c.open ? t.up + '99' : t.down + '99',
      }));
      volume.setData(volData);
    }

    for (const ol of overlays) {
      if (ol.visible === false) continue;

      if (ol.renderAs === 'priceLine') {
        // Draw a horizontal price line on the candle series at the most recent value,
        // with the series label written to the right axis. Mirrors uanalyze's
        // 週守/月守/多攻/空守 horizontal markers on the K-line.
        const last = ol.data[ol.data.length - 1];
        if (!last) continue;
        candle.createPriceLine({
          price: last.value,
          color: ol.color,
          lineWidth: (ol.width ?? 1) as 1 | 2 | 3 | 4,
          lineStyle: DASH_MAP[ol.dash ?? 'dashed'],
          axisLabelVisible: true,
          title: (ol.markerText ?? ol.label).replace(/\s*\(.*\)\s*$/, ''),
        });
        continue;
      }

      if (ol.renderAs === 'markers' || ol.renderAs === 'labels') {
        const text = ol.renderAs === 'labels' ? (ol.markerText ?? ol.label.replace(/\s*\(.*\)\s*$/, '')) : undefined;
        for (const pt of ol.data) {
          markers.push({
            time: pt.time,
            position: ol.markerPosition ?? 'aboveBar',
            color: ol.color,
            shape: ol.markerShape ?? 'circle',
            size: ol.renderAs === 'labels' ? 0 : 1,
            text,
          });
        }
        continue;
      }
      const line = chart.addLineSeries({
        color: ol.color,
        lineWidth: ((ol.width ?? 1) as 1 | 2 | 3 | 4),
        lineStyle: DASH_MAP[ol.dash ?? 'solid'],
        priceLineVisible: false,
        lastValueVisible: false,
        title: '', // hide right-side badge; rely on the bottom legend instead
        crosshairMarkerVisible: true,
        baseLineVisible: false,
      });
      line.setData(ol.data as LineData[]);
    }
    if (markers.length > 0) {
      // sort by time ascending — required by lightweight-charts
      markers.sort((a, b) => (a.time as number) - (b.time as number));
      candle.setMarkers(markers);
    }

    chart.timeScale().fitContent();

    const ro = new ResizeObserver(() => {
      if (containerRef.current) chart.applyOptions({ width: containerRef.current.clientWidth });
    });
    ro.observe(containerRef.current);

    return () => {
      ro.disconnect();
      chart.remove();
      chartRef.current = null;
    };
  }, [ohlcv, overlays, height, showVolume]);

  const resetView = useCallback(() => {
    chartRef.current?.timeScale().fitContent();
  }, []);

  // Use a stable key so React re-mounts the chart container if overlays/options change.
  const key = `${ohlcv.length}-${overlays.length}-${height}-${showVolume}`;
  return (
    <div key={key} className="relative w-full" style={{ height }}>
      <div ref={containerRef} className="w-full h-full" />
      {title && (
        <div className="absolute top-1 left-2 text-2xs font-mono text-text-muted pointer-events-none z-10 bg-bg-surface/60 px-1 rounded-sm">
          {title}
        </div>
      )}
      <ChartToolbar>
        <ToolbarButton onClick={resetView} title="重置視圖 (fit content)">
          <ResetIcon />
        </ToolbarButton>
      </ChartToolbar>
    </div>
  );
}

/** Parse YYYYMMDD or YYYY-MM-DD into a UTCTimestamp (seconds since epoch, UTC). */
export function toTs(period: string): UTCTimestamp | null {
  const s = String(period);
  let y: number, m: number, d: number;
  if (/^\d{8}$/.test(s)) {
    y = +s.slice(0, 4); m = +s.slice(4, 6); d = +s.slice(6, 8);
  } else if (/^\d{4}-\d{2}-\d{2}$/.test(s)) {
    y = +s.slice(0, 4); m = +s.slice(5, 7); d = +s.slice(8, 10);
  } else if (/^\d{6}$/.test(s)) {
    y = +s.slice(0, 4); m = +s.slice(4, 6); d = 1;
  } else {
    return null;
  }
  // Lightweight Charts expects UTC seconds (midnight UTC of the day)
  return Math.floor(Date.UTC(y, m - 1, d) / 1000) as UTCTimestamp;
}
