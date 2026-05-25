import { useInView } from '../../lib/useInView';
import { useRef } from 'react';
import { useBlockData } from '../../api/hooks';
import { useStockStore } from '../../lib/stockStore';
import { Card } from '../../components/ui/Card';
import { Skeleton } from '../../components/ui/Skeleton';
import { Badge } from '../../components/ui/Badge';
import { ErrorBoundary } from '../../components/ui/ErrorBoundary';
import { BlockRenderer } from './BlockRenderer';
import type { BlockMeta } from '../../api/types';

interface Props {
  tabIndex: number;
  block: BlockMeta;
}

const COL_SPAN: Record<number, string> = {
  12: 'col-span-12',
  8:  'col-span-12 md:col-span-8',
  6:  'col-span-12 md:col-span-6',
  4:  'col-span-12 md:col-span-6 lg:col-span-4',
};

export function BlockCard({ tabIndex, block }: Props) {
  const ref = useRef<HTMLDivElement>(null);
  const inView = useInView(ref, '300px');
  const stockId = useStockStore((s) => s.stockId);
  const { data, isLoading, error } = useBlockData(tabIndex, block.index, stockId, inView);

  const subtitle = (
    <span className="font-mono">
      {block.type ?? '—'} · {block.model ?? '—'}
    </span>
  );

  return (
    <div ref={ref} className={COL_SPAN[block.width] ?? 'col-span-12'}>
      <Card
        title={block.name}
        subtitle={subtitle}
        toolbar={
          <Badge tone={block.type ? 'info' : 'muted'}>{block.type ?? 'unknown'}</Badge>
        }
      >
        {!inView ? (
          <Skeleton />
        ) : isLoading ? (
          <Skeleton />
        ) : error ? (
          <div className="text-2xs text-danger font-mono">{String(error)}</div>
        ) : data?.error ? (
          <div className="text-2xs text-danger font-mono">{data.error}</div>
        ) : data ? (
          <ErrorBoundary>
            <BlockRenderer block={block} data={data} />
          </ErrorBoundary>
        ) : null}
      </Card>
    </div>
  );
}
