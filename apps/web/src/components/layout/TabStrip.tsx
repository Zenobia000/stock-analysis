import { Link, useParams } from 'react-router-dom';
import { useTabs } from '../../api/hooks';
import clsx from '../../lib/clsx';

export function TabStrip() {
  const { slug: activeSlug } = useParams<{ slug: string }>();
  const { data: tabs, isLoading } = useTabs();

  return (
    <nav
      className="bg-bg-surface border-b border-border-subtle overflow-x-auto whitespace-nowrap"
      aria-label="dashboard tabs"
    >
      <div className="flex items-stretch px-2 py-1 gap-px">
        {isLoading && (
          <div className="text-text-muted text-2xs px-3 py-1.5">Loading tabs…</div>
        )}
        {tabs?.map((t) => {
          const isActive = t.slug === activeSlug;
          return (
            <Link
              key={t.slug}
              to={`/tab/${t.slug}`}
              className={clsx(
                'px-3 py-1.5 text-xs rounded-sm transition-colors',
                'hover:bg-bg-hover',
                isActive
                  ? 'bg-accent-primary/20 text-accent-primary border-b-2 border-accent-primary'
                  : 'text-text-secondary border-b-2 border-transparent',
              )}
            >
              <span className="font-mono text-text-muted mr-1.5">
                {String(t.index).padStart(2, '0')}
              </span>
              {t.tab}
            </Link>
          );
        })}
      </div>
    </nav>
  );
}
