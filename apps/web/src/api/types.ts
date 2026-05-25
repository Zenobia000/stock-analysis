/** Mirrors apps/api/src/api/schemas/common.py */

export interface TabSummary {
  index: number;
  tab: string;
  slug: string;
  block_count: number;
}

export interface BlockMeta {
  index: number;
  sort: number | null;
  name: string;
  model: string | null;
  type: string | null;
  width: number;
  options: string | null;
  faq: string | null;
}

export interface TabDetail {
  index: number;
  tab: string;
  slug: string;
  blocks: BlockMeta[];
}

export interface BlockData {
  type: string | null;
  name: string;
  model: string | null;
  stock_id: string;
  label_map: Record<string, string>;
  payload: Record<string, unknown>;
  error: string | null;
  elapsed_ms: number;
}
