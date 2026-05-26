import type { BlockData } from '../../../../api/types';

interface NewsItem {
  title: string;
  url?: string;
  source?: string;
  date?: string;
}

function extract(data: BlockData): NewsItem[] {
  const inner = (data.payload as any)?.data?.data;
  if (!inner) return [];
  const rows: any[] = Array.isArray(inner) ? inner : Object.values(inner);
  return rows
    .filter((r) => r && typeof r === 'object')
    .map((r: any) => ({
      title: r.title ?? r.Title ?? r.headline ?? r.subject ?? 'untitled',
      url: r.url ?? r.URL ?? r.link ?? r.Link,
      source: r.source ?? r.Source ?? r.publisher,
      date: r.date ?? r.Date ?? r.publishedAt ?? r.published_at ?? r.time,
    }));
}

export function NewsBlock({ data }: { data: BlockData }) {
  const items = extract(data);
  if (items.length === 0) {
    return <div className="text-2xs text-text-muted">no news</div>;
  }
  return (
    <div className="max-h-[460px] overflow-auto flex flex-col">
      {items.slice(0, 100).map((it, i) => (
        <a
          key={i}
          href={it.url ?? '#'}
          target="_blank"
          rel="noopener noreferrer"
          className="block px-2 py-1.5 border-b border-border-subtle hover:bg-bg-hover transition-colors"
        >
          <div className="text-xs text-text-primary leading-snug">{it.title}</div>
          {(it.source || it.date) && (
            <div className="text-2xs text-text-muted font-mono mt-0.5">
              {[it.source, it.date].filter(Boolean).join(' · ')}
            </div>
          )}
        </a>
      ))}
    </div>
  );
}
