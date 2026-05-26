import type { BlockData } from '../../../../api/types';

/** Find first non-empty string inside a nested mapping (OLD content.py recursion). */
function findFirstString(obj: any, depth = 0): string | null {
  if (depth > 4) return null;
  if (typeof obj === 'string') {
    return obj.trim() ? obj : null;
  }
  if (!obj || typeof obj !== 'object') return null;
  // OLD checks Data / Explanation / content / text keys when value is a wrapper
  for (const k of ['Data', 'Explanation', 'content', 'text', 'html', 'intro', 'Introduction', 'Description']) {
    const v = obj[k];
    if (typeof v === 'string' && v.trim()) return v;
  }
  // Otherwise walk values recursively
  for (const v of Object.values(obj)) {
    const r = findFirstString(v, depth + 1);
    if (r) return r;
  }
  return null;
}

/** Renders article HTML / company introduction / arbitrary content payload. */
export function ContentBlock({ data }: { data: BlockData }) {
  const payload = data.payload as any;
  const top = payload?.data;

  let html: string | null = null;
  if (typeof payload === 'string') html = payload;
  else if (typeof top === 'string') html = top;
  else html = findFirstString(top) ?? findFirstString(payload);

  if (!html) {
    return (
      <div className="text-2xs font-mono text-text-muted py-2">
        no content
      </div>
    );
  }

  return (
    <div
      className="text-sm text-text-primary leading-relaxed max-h-[480px] overflow-auto pr-1
        [&_a]:text-accent-primary [&_a:hover]:underline
        [&_h1]:text-base [&_h1]:font-semibold [&_h1]:mb-2 [&_h1]:mt-3
        [&_h2]:text-sm [&_h2]:font-semibold [&_h2]:mb-1.5 [&_h2]:mt-2.5
        [&_h3]:text-sm [&_h3]:font-medium [&_h3]:mb-1 [&_h3]:mt-2
        [&_p]:mb-1.5
        [&_ul]:list-disc [&_ul]:ml-4 [&_ul]:mb-1.5
        [&_ol]:list-decimal [&_ol]:ml-4 [&_ol]:mb-1.5
        [&_strong]:text-text-primary [&_strong]:font-semibold
        [&_em]:text-accent-warm
        [&_img]:my-2 [&_img]:rounded
      "
      dangerouslySetInnerHTML={{ __html: html }}
    />
  );
}
