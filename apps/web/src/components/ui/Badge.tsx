import { type ReactNode } from 'react';
import clsx from '../../lib/clsx';

type Tone = 'default' | 'info' | 'up' | 'down' | 'warn' | 'muted';

const TONE: Record<Tone, string> = {
  default: 'bg-bg-elevated text-text-secondary',
  info:    'bg-accent-primary/15 text-accent-primary',
  up:      'bg-up/15 text-up',
  down:    'bg-down/15 text-down',
  warn:    'bg-accent-warm/15 text-accent-warm',
  muted:   'bg-bg-elevated text-text-muted',
};

export function Badge({
  children,
  tone = 'default',
  className,
}: {
  children: ReactNode;
  tone?: Tone;
  className?: string;
}) {
  return (
    <span
      className={clsx(
        'inline-flex items-center px-1.5 py-0.5 rounded-sm',
        'text-2xs uppercase tracking-wider font-medium font-mono',
        TONE[tone],
        className,
      )}
    >
      {children}
    </span>
  );
}
