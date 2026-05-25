const BASE = '/api/v2';

async function fetchJSON<T>(path: string): Promise<T> {
  const res = await fetch(`${BASE}${path}`, {
    headers: { 'accept': 'application/json' },
  });
  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText} for ${path}`);
  }
  return res.json() as Promise<T>;
}

export const api = {
  listTabs: () => fetchJSON<import('./types').TabSummary[]>('/tabs'),
  getTab: (slug: string) => fetchJSON<import('./types').TabDetail>(`/tabs/${encodeURIComponent(slug)}`),
  getBlockData: (tabIndex: number, blockIdx: number, stockId: string) =>
    fetchJSON<import('./types').BlockData>(
      `/blocks/${tabIndex}/${blockIdx}/data?stock_id=${encodeURIComponent(stockId)}`,
    ),
  getDefaultStock: () => fetchJSON<{ stock_id: string }>('/stocks/default'),
};
