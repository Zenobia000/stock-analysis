import type { BlockData } from '../../../../api/types';

/** Read-only view of stock notes (write-back deferred to P2). */
export function StockNoteBlock({ data }: { data: BlockData }) {
  const inner = (data.payload as any)?.data?.data;
  if (!inner) return <div className="text-2xs text-text-muted">no note</div>;

  let text: string | null = null;
  if (typeof inner === 'string') text = inner;
  else if (typeof inner === 'object') {
    text = inner.note ?? inner.Note ?? inner.content ?? inner.Content ?? null;
    if (!text) {
      const stockNotes = inner[data.stock_id];
      if (typeof stockNotes === 'string') text = stockNotes;
    }
  }

  if (!text) {
    return (
      <div className="text-2xs text-text-muted py-2 font-mono">
        (尚無研究筆記)
      </div>
    );
  }

  return (
    <div className="text-sm text-text-primary whitespace-pre-wrap leading-relaxed bg-bg-base border border-border-subtle rounded-sm p-2 max-h-[280px] overflow-auto">
      {text}
    </div>
  );
}
