/** Numeric/date display helpers. */

export function fmtValue(v: unknown): string {
  if (v == null || v === '') return '-';
  if (typeof v === 'number') return fmtNumber(v);
  if (typeof v === 'string') {
    const num = parseFloat(v);
    if (!isNaN(num) && /^-?\d+(\.\d+)?$/.test(v.trim())) return fmtNumber(num);
    return v;
  }
  return String(v);
}

export function fmtNumber(n: number): string {
  if (!Number.isFinite(n)) return '-';
  const abs = Math.abs(n);
  if (abs >= 1000 && Number.isInteger(n)) return n.toLocaleString('en-US');
  if (abs >= 1000) return n.toLocaleString('en-US', { maximumFractionDigits: 0 });
  if (Number.isInteger(n)) return String(n);
  return n.toFixed(2);
}

const URL_RE = /^https?:\/\/\S+$/i;
export const isUrl = (s: unknown): s is string =>
  typeof s === 'string' && URL_RE.test(s.trim());

export function periodDisplay(p: string | number): string {
  const s = String(p);
  if (/^\d{4}Q[1-4]$/.test(s)) return s.slice(2);
  if (/^\d{6}$/.test(s)) return `${s.slice(2, 4)}/${s.slice(4, 6)}`;
  if (/^\d{8}$/.test(s)) return `${s.slice(0, 4)}-${s.slice(4, 6)}-${s.slice(6, 8)}`;
  return s;
}
