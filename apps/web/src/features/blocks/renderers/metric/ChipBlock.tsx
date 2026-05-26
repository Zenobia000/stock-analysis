import type { BlockData } from '../../../../api/types';
import { Badge } from '../../../../components/ui/Badge';
import { fmtValue, periodDisplay } from '../../../../lib/format';

interface Chip {
  code: string;
  label: string;
  value: unknown;
  period?: string;
  unit: string;
  order: number;
}

/** OLD app/components/chip.py LABEL dict — covers FundFlow_InstitutionalInvestors keys. */
const LABEL_OVERRIDES: Record<string, string> = {
  QFIITradingNetshares_ConsecutiveBuyOrSell_latestonly: '外資連續買賣超日數',
  LocalFundTradingNetshares_ConsecutiveBuyOrSell_latestonly: '投信連續買賣超日數',
  ProprietaryTradingNetshares_Total_ConsecutiveBuyOrSell_latestonly: '自營商連續買賣超日數',
  Big3TradingNetshares_latestonly: '三大法人當日買賣超(股)',
  Big3TradingNetshares_Cumulative_5D_latestonly: '三大法人 5 日累計',
  Big3TradingNetshares_Cumulative_10D_latestonly: '三大法人 10 日累計',
  Big3TradingNetshares_Cumulative_20D_latestonly: '三大法人 20 日累計',
  Big3TradingNetshares_Cumulative_60D_latestonly: '三大法人 60 日累計',
  Big3TradingNetshares_Cumulative_120D_latestonly: '三大法人 120 日累計',
  Big3TradingNetshares_Cumulative_240D_latestonly: '三大法人 240 日累計',
  Big3TradingNetshares_Cumulative_1D_AsofTotalShares_latestonly: '當日佔流通(%)',
  Big3TradingNetshares_Cumulative_5D_AsofTotalShares_latestonly: '5 日佔流通(%)',
  Big3TradingNetshares_Cumulative_10D_AsofTotalShares_latestonly: '10 日佔流通(%)',
  Big3TradingNetshares_Cumulative_20D_AsofTotalShares_latestonly: '20 日佔流通(%)',
  Big3TradingNetshares_Cumulative_60D_AsofTotalShares_latestonly: '60 日佔流通(%)',
  Big3TradingNetshares_Cumulative_120D_AsofTotalShares_latestonly: '120 日佔流通(%)',
  Big3TradingNetshares_Cumulative_240D_AsofTotalShares_latestonly: '240 日佔流通(%)',
};

function extract(data: BlockData): Chip[] {
  const inner = (data.payload as any)?.data?.data;
  if (!inner || typeof inner !== 'object') return [];
  const chips = Object.entries(inner).map(([code, raw]: [string, any]) => {
    let value: unknown = null;
    let period: string | undefined;
    if (raw && typeof raw === 'object') {
      const D = raw.Data;
      if (D && typeof D === 'object' && !Array.isArray(D)) {
        const keys = Object.keys(D).sort();
        if (keys.length) {
          const last = keys[keys.length - 1];
          value = D[last];
          period = last;
        }
      } else if (D !== undefined) {
        value = D;
      }
    } else if (raw != null && (typeof raw === 'number' || typeof raw === 'string')) {
      value = raw;
    }
    return {
      code,
      label:
        LABEL_OVERRIDES[code] ??
        raw?.ChineseAccount ??
        raw?.EnglishAccount ??
        data.label_map[code] ??
        code,
      value,
      period,
      unit: String(raw?.UnitRef ?? '').replace(/[()]/g, '').trim(),
      order: Number(raw?.Order ?? 999),
    };
  });
  chips.sort((a, b) => a.order - b.order);
  return chips;
}

export function ChipBlock({ data }: { data: BlockData }) {
  const chips = extract(data);
  if (chips.length === 0) return <div className="text-2xs text-text-muted">no chips</div>;

  return (
    <div className="flex flex-wrap gap-1.5">
      {chips.map((c) => {
        const num = typeof c.value === 'number' ? c.value : parseFloat(c.value as string);
        // 台股慣例：正值=漲(紅)、負值=跌(綠)
        const tone = Number.isFinite(num)
          ? num > 0
            ? 'up'
            : num < 0
              ? 'down'
              : 'muted'
          : 'default';
        return (
          <div
            key={c.code}
            className="flex flex-col items-start gap-0.5 bg-bg-elevated border border-border-subtle rounded-sm px-2 py-1"
          >
            <div className="text-[10px] uppercase tracking-wider text-text-muted">
              {c.label}
              {c.unit && <span className="ml-1 text-text-disabled">({c.unit})</span>}
            </div>
            <div className="flex items-baseline gap-1">
              <Badge tone={tone}>{fmtValue(c.value)}</Badge>
              {c.period && (
                <span className="text-2xs text-text-muted font-mono">
                  {periodDisplay(c.period)}
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
