import type { OverlayLine, OverlayDash } from './KLineCanvas';

const DASH_PATTERN: Record<OverlayDash, string> = {
  solid: '',
  dashed: '4 2',
  dotted: '1 2',
};

interface Props {
  overlays: OverlayLine[];
  toggles: Record<string, boolean>;
  onToggle: (label: string) => void;
}

/**
 * Compact legend chip row under K-line charts.
 * Groups overlays by `group` field; click a chip to hide/show that line.
 */
export function OverlayLegend({ overlays, toggles, onToggle }: Props) {
  if (overlays.length === 0) return null;

  // Group by .group; preserve insertion order
  const groups = new Map<string, OverlayLine[]>();
  for (const ol of overlays) {
    const k = ol.group ?? '其他';
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k)!.push(ol);
  }

  return (
    <div className="flex flex-wrap items-start gap-2 px-1 py-1">
      {[...groups.entries()].map(([group, lines]) => (
        <div key={group} className="flex items-center gap-1">
          <span className="text-[10px] uppercase tracking-wider text-text-muted font-mono">
            {group}
          </span>
          <div className="flex flex-wrap gap-1">
            {lines.map((ol) => {
              const visible = toggles[ol.label] !== false;
              return (
                <button
                  key={ol.label}
                  type="button"
                  onClick={() => onToggle(ol.label)}
                  className={
                    'inline-flex items-center gap-1 px-1.5 py-0.5 rounded-sm text-[10px] font-mono transition-opacity ' +
                    (visible
                      ? 'bg-bg-elevated text-text-secondary hover:bg-bg-hover'
                      : 'bg-bg-base text-text-disabled line-through')
                  }
                  title={visible ? '點擊隱藏' : '點擊顯示'}
                >
                  <svg width="14" height="6" className="shrink-0">
                    <line
                      x1="0" y1="3" x2="14" y2="3"
                      stroke={ol.color}
                      strokeWidth={ol.width ?? 1.4}
                      strokeDasharray={DASH_PATTERN[ol.dash ?? 'solid']}
                      opacity={visible ? 1 : 0.4}
                    />
                  </svg>
                  <span className="truncate max-w-[140px]">{ol.label}</span>
                </button>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );
}
