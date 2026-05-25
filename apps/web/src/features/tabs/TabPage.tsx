import { useParams } from 'react-router-dom';
import { useTab } from '../../api/hooks';
import { BlockCard } from '../blocks/BlockCard';
import { Skeleton } from '../../components/ui/Skeleton';

export function TabPage() {
  const { slug } = useParams<{ slug: string }>();
  const { data: tab, isLoading, error } = useTab(slug);

  if (isLoading) {
    return (
      <div className="p-3 max-w-screen-2xl mx-auto">
        <Skeleton lines={6} />
      </div>
    );
  }
  if (error || !tab) {
    return (
      <div className="p-4 text-danger font-mono text-2xs">
        Failed to load tab {slug}: {String(error)}
      </div>
    );
  }

  return (
    <div className="p-2 max-w-screen-2xl mx-auto">
      <div className="grid grid-cols-12 gap-2">
        {tab.blocks.map((b) => (
          <BlockCard key={b.index} tabIndex={tab.index} block={b} />
        ))}
      </div>
    </div>
  );
}
