import type { BlockData } from '../../../../api/types';
import { isUrl } from '../../../../lib/format';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

export function CompanyInfoBlock({ data }: { data: BlockData }) {
  const inner = (data.payload as any)?.data?.data;
  if (!inner || typeof inner !== 'object') {
    return <div className="text-2xs text-text-muted">no info</div>;
  }
  const entries = Object.entries(inner) as Array<[string, unknown]>;
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 gap-x-4 gap-y-1.5 text-xs">
      {entries.map(([k, v]) => (
        <div key={k} className="flex items-start gap-2 py-0.5 border-b border-border-subtle">
          <span className="text-text-muted uppercase tracking-wider text-[10px] w-24 shrink-0 truncate">
            {data.label_map[k] ?? k}
          </span>
          <span className="text-text-secondary font-mono break-all">
            {v == null || v === '' ? (
              <em className="text-text-muted">—</em>
            ) : isUrl(v) ? (
              <a
                href={String(v)}
                target="_blank"
                rel="noopener noreferrer"
                className="text-accent-primary hover:underline"
              >
                {String(v)}
              </a>
            ) : typeof v === 'string' && EMAIL_RE.test(v) ? (
              <a href={`mailto:${v}`} className="text-accent-primary hover:underline">
                {v}
              </a>
            ) : (
              String(v)
            )}
          </span>
        </div>
      ))}
    </div>
  );
}
