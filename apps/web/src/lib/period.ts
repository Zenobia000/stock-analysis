/** Convert uanalyze period codes to readable timestamps.
 *  Supported: YYYYMM (e.g. "202404"), YYYYQn (e.g. "2024Q1"), YYYYMMDD. */

export function periodToDate(p: string): Date | null {
  const s = String(p);
  if (/^\d{6}$/.test(s)) {
    const y = +s.slice(0, 4);
    const m = +s.slice(4, 6);
    return new Date(y, m - 1, 1);
  }
  if (/^\d{4}Q[1-4]$/.test(s)) {
    const y = +s.slice(0, 4);
    const q = +s.slice(5);
    return new Date(y, (q - 1) * 3, 1);
  }
  if (/^\d{8}$/.test(s)) {
    return new Date(+s.slice(0, 4), +s.slice(4, 6) - 1, +s.slice(6, 8));
  }
  const d = new Date(s);
  return isNaN(d.getTime()) ? null : d;
}

export function periodDisplay(p: string): string {
  const s = String(p);
  if (/^\d{4}Q[1-4]$/.test(s)) return s.slice(2);
  if (/^\d{6}$/.test(s)) return `${s.slice(2, 4)}/${s.slice(4, 6)}`;
  if (/^\d{8}$/.test(s)) return `${s.slice(0, 4)}-${s.slice(4, 6)}-${s.slice(6, 8)}`;
  return s;
}
