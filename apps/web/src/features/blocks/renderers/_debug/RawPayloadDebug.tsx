import type { BlockData } from '../../../../api/types';

/** Debug placeholder while real renderers are being built (Phase C/D). */
export function RawPayloadDebug({ data }: { data: BlockData }) {
  const keys = Object.keys(data.payload);
  const inner = data.payload['data'];
  const innerKeys = inner && typeof inner === 'object' ? Object.keys(inner).slice(0, 8) : [];

  return (
    <div className="text-2xs font-mono text-text-secondary space-y-1">
      <div>
        <span className="text-text-muted">stock_id:</span> {data.stock_id}{' '}
        <span className="text-text-muted">elapsed:</span> {data.elapsed_ms.toFixed(0)}ms
      </div>
      <div>
        <span className="text-text-muted">payload keys:</span>{' '}
        {keys.length === 0 ? <em>(empty)</em> : keys.join(', ')}
      </div>
      {innerKeys.length > 0 && (
        <div className="truncate">
          <span className="text-text-muted">data.* :</span> {innerKeys.join(', ')}
        </div>
      )}
      <div>
        <span className="text-text-muted">label_map:</span>{' '}
        {Object.keys(data.label_map).length} entries
      </div>
    </div>
  );
}
