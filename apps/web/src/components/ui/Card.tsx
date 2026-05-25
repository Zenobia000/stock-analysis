import { type ReactNode } from 'react';
import clsx from '../../lib/clsx';

interface CardProps {
  title?: ReactNode;
  subtitle?: ReactNode;
  toolbar?: ReactNode;
  children: ReactNode;
  className?: string;
  /** When set, removes inner padding (useful for full-bleed charts) */
  flush?: boolean;
}

export function Card({ title, subtitle, toolbar, children, className, flush }: CardProps) {
  return (
    <div
      className={clsx(
        'flex flex-col rounded',
        'bg-bg-surface border border-border-subtle',
        'shadow-[0_1px_0_rgba(0,0,0,0.4)]',
        className,
      )}
    >
      {(title || toolbar) && (
        <div
          className={clsx(
            'flex items-center justify-between',
            'px-3 py-2 border-b border-border-subtle',
            'min-h-[36px]',
          )}
        >
          <div className="flex flex-col min-w-0">
            {title && (
              <div className="text-text-primary text-sm font-medium tracking-wide truncate">
                {title}
              </div>
            )}
            {subtitle && (
              <div className="text-text-muted text-2xs mt-0.5 truncate">{subtitle}</div>
            )}
          </div>
          {toolbar && <div className="flex items-center gap-1 shrink-0">{toolbar}</div>}
        </div>
      )}
      <div className={clsx('flex-1 min-w-0', flush ? 'p-0' : 'p-3')}>
        {children}
      </div>
    </div>
  );
}
