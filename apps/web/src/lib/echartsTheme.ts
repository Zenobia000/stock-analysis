/** Refinitiv-style dark theme for ECharts.
 *  Read tokens from globals.css (CSS variables) so the chart matches the rest of the UI. */

function cssVar(name: string, fallback: string): string {
  if (typeof window === 'undefined') return fallback;
  const v = getComputedStyle(document.documentElement).getPropertyValue(name).trim();
  return v || fallback;
}

export function getEchartsTheme() {
  return {
    bg:           cssVar('--bg-surface', '#1A1F26'),
    grid:         cssVar('--grid-line', '#1F2937'),
    text:         cssVar('--text-primary', '#D1D5DB'),
    textMuted:    cssVar('--text-muted', '#6B7280'),
    accent:       cssVar('--accent-primary', '#4FC3F7'),
    warm:         cssVar('--accent-warm', '#FFB74D'),
    up:           cssVar('--color-up', '#EF5350'),
    down:         cssVar('--color-down', '#26A69A'),
    surface:      cssVar('--bg-elevated', '#232931'),
    crosshair:    cssVar('--crosshair', '#4FC3F7'),
    borderStrong: cssVar('--border-strong', '#4A5568'),
  };
}

/** Curated colour palette for multi-series line/bar charts.
 *  Order picked so the most distinguishable colours come first. */
export const SERIES_PALETTE = [
  '#4FC3F7', // cyan
  '#FFB74D', // orange
  '#AB47BC', // purple
  '#66BB6A', // green
  '#EF5350', // red
  '#FFEE58', // yellow
  '#26A69A', // teal
  '#EC407A', // pink
  '#7E57C2', // deep purple
  '#42A5F5', // blue
];

/** Common axis style — gridlines + tick labels in muted tones. */
export function axisCommon(theme = getEchartsTheme()) {
  return {
    axisLine: { lineStyle: { color: theme.grid } },
    axisTick: { lineStyle: { color: theme.grid } },
    axisLabel: {
      color: theme.textMuted,
      fontSize: 10,
      fontFamily: 'JetBrains Mono, monospace',
    },
    splitLine: { lineStyle: { color: theme.grid, type: 'solid' as const } },
  };
}
