import type { BlockData } from '../../../../api/types';
import { Badge } from '../../../../components/ui/Badge';

interface Group {
  label: string;
  hit: boolean;
  sample: string[];
  total: number;
  hasMore: boolean;
}

function extract(data: BlockData): Group[] {
  const inner = (data.payload as any)?.data?.data;
  if (!inner || typeof inner !== 'object') return [];
  const out: Group[] = [];
  for (const [code, raw] of Object.entries(inner as Record<string, any>)) {
    if (!raw || typeof raw !== 'object') continue;
    const stocks = raw.stocks ?? raw.list ?? raw.Data ?? [];
    let stockList: string[];
    if (Array.isArray(stocks)) {
      stockList = stocks.map(String);
    } else if (stocks && typeof stocks === 'object') {
      stockList = Object.keys(stocks);
    } else {
      stockList = [];
    }
    const SAMPLE_CAP = 8;
    out.push({
      label: raw.ChineseAccount ?? raw.EnglishAccount ?? data.label_map[code] ?? code,
      hit: stockList.includes(data.stock_id),
      sample: stockList.slice(0, SAMPLE_CAP),
      total: stockList.length,
      hasMore: stockList.length > SAMPLE_CAP,
    });
  }
  return out;
}

export function SelectionBlock({ data }: { data: BlockData }) {
  const groups = extract(data);
  if (groups.length === 0) {
    return <div className="text-2xs text-text-muted">no selection</div>;
  }
  return (
    <div className="flex flex-col gap-1.5">
      {groups.map((g, i) => {
        // Distinct badge tones: hit=up, has-list=info, empty=muted (OLD bg-primary/danger/light convention)
        const tone = g.hit ? 'up' : g.total > 0 ? 'info' : 'muted';
        return (
          <div
            key={i}
            className="flex items-start gap-2 bg-bg-elevated border border-border-subtle rounded-sm px-2 py-1.5"
          >
            <Badge tone={tone} className="shrink-0">
              {g.hit ? '命中' : g.total > 0 ? `${g.total} 檔` : '未命中'}
            </Badge>
            <div className="flex-1 min-w-0">
              <div className="text-xs text-text-primary truncate">{g.label}</div>
              {g.total > 0 && (
                <div className="text-2xs text-text-muted font-mono mt-0.5">
                  {g.sample.join(' ')}
                  {g.hasMore && <span className="text-text-disabled"> … +{g.total - g.sample.length}</span>}
                </div>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
