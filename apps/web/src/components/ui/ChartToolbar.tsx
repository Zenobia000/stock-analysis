import type { ReactNode } from 'react';

/**
 * Small toolbar floating over the top-right corner of a chart.
 * Used for "reset view", screenshot, fullscreen etc.
 */
export function ChartToolbar({ children }: { children: ReactNode }) {
  return (
    <div className="absolute top-1 right-1 z-20 flex items-center gap-0.5 opacity-70 hover:opacity-100 transition-opacity">
      {children}
    </div>
  );
}

interface ToolbarButtonProps {
  onClick: () => void;
  title: string;
  children: ReactNode;
}

export function ToolbarButton({ onClick, title, children }: ToolbarButtonProps) {
  return (
    <button
      type="button"
      onClick={onClick}
      title={title}
      aria-label={title}
      className="
        w-6 h-6 flex items-center justify-center
        rounded-sm bg-bg-elevated/80 hover:bg-accent-primary/30
        text-text-secondary hover:text-accent-primary
        border border-border-subtle hover:border-accent-primary
        transition-colors
      "
    >
      {children}
    </button>
  );
}

/** Reset / "fit content" icon — outward arrows from a centre point. */
export function ResetIcon() {
  return (
    <svg width="12" height="12" viewBox="0 0 16 16" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
      <path d="M2 6V2h4" />
      <path d="M14 6V2h-4" />
      <path d="M2 10v4h4" />
      <path d="M14 10v4h-4" />
    </svg>
  );
}
