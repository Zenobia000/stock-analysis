"""stockComparison renderer — covers tab 20 (1 block, default landing).

Workflow:
  1. GET /data_fetch/api/StockComparisonStockPool/<stock_id> → list of peer IDs.
  2. For target + each peer, GET /data_fetch/api/StockComparison/<id>
     → column-major dict of metrics with ChineseAccount, UnitRef, Order, Data.
  3. Render table: rows = metrics, columns = [target, peer1, peer2, ...].
     Each cell shows the latest period value (most recent key in Data).

We only fetch the model declared on the block (StockComparisonStockPool); the
peer-comparison endpoint name is fixed at `StockComparison` and discovered
from network capture in output/scan/20_*/network.json.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.labels import fmt_value, period_display
from app.layout import Block

COMPARE_MODEL = "StockComparison"
MAX_PEERS = 6  # pool typically has 5, but be defensive


@register("stockComparison")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    pool_model = block.model or "StockComparisonStockPool"
    try:
        pool_payload = client.get_dataset(pool_model, stock_id)
    except Exception as e:
        return _err(block, f"pool fetch failed: {e}")

    pool_data = pool_payload.get("data") or {}
    peer_ids = pool_data.get("data") or []
    if not isinstance(peer_ids, list):
        return _err(block, "peer pool payload not a list")
    peer_ids = [str(x) for x in peer_ids[:MAX_PEERS]]

    targets = [stock_id, *peer_ids]
    columns: list[dict] = []
    for sid in targets:
        try:
            payload = client.get_dataset(COMPARE_MODEL, sid)
        except Exception as e:
            columns.append({"stock_id": sid, "name": sid, "metrics": {}, "error": str(e)})
            continue
        d = payload.get("data") or {}
        columns.append({
            "stock_id": sid,
            "name": d.get("stock_name") or sid,
            "metrics": d.get("data") or {},
            "error": None,
        })

    rows = _merge_metric_rows(columns)
    if not rows:
        return _err(block, "no metrics returned by StockComparison")

    title = block.name
    if pool_data.get("stock_name"):
        title = f"{block.name} — {pool_data['stock_name']} ({pool_data.get('stock_code', stock_id)})"

    head_cells = "".join(
        f"<th class='text-end'>"
        f"<div>{_h(c['name'])}</div>"
        f"<small class='text-muted'>{_h(c['stock_id'])}</small>"
        f"</th>"
        for c in columns
    )

    body_rows = "".join(_render_row(metric_key, label, unit, period, columns)
                        for metric_key, label, unit, period in rows)

    target_badge = (
        f"<span class='badge bg-primary me-2'>主</span>{_h(stock_id)}"
        if stock_id else ""
    )

    return f"""
<div class="card block-card stock-comparison-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">stockComparison · {target_badge} vs {len(peer_ids)} 同業</small>
  </div>
  <div class="card-body p-0">
    <div class="table-responsive" style="max-height:640px;overflow:auto;">
      <table class="table table-sm table-striped table-hover mb-0">
        <thead class="table-light sticky-top">
          <tr>
            <th style="min-width:180px;">指標</th>
            <th class="text-end" style="min-width:70px;">最新期</th>
            {head_cells}
          </tr>
        </thead>
        <tbody>{body_rows}</tbody>
      </table>
    </div>
  </div>
</div>
"""


def _merge_metric_rows(columns: list[dict]) -> list[tuple[str, str, str, str]]:
    """Build ordered metric rows from the union of all columns' metric keys.

    Returns list of (metric_code, chinese_label, unit, latest_period_for_display).
    """
    seen: dict[str, dict] = {}
    for c in columns:
        m = c["metrics"]
        if not isinstance(m, Mapping):
            continue
        for code, series in m.items():
            if not isinstance(series, Mapping):
                continue
            if code in seen:
                continue
            seen[code] = {
                "label": series.get("ChineseAccount") or code,
                "english": series.get("EnglishAccount") or "",
                "unit": (series.get("UnitRef") or "").strip("()"),
                "order": _safe_int(series.get("Order")),
            }
    ordered = sorted(seen.items(), key=lambda kv: kv[1]["order"])

    rows: list[tuple[str, str, str, str]] = []
    for code, info in ordered:
        latest = _latest_period(code, columns)
        if not latest:
            continue  # every column had empty Data for this metric — skip
        rows.append((code, info["label"], info["unit"], latest))
    return rows


def _render_row(
    metric_key: str,
    label: str,
    unit: str,
    period: str,
    columns: list[dict],
) -> str:
    label_html = _h(label) + (
        f" <small class='text-muted'>({_h(unit)})</small>" if unit else ""
    )
    period_html = _h(period_display(period)) if period else "-"
    cells: list[str] = []
    for c in columns:
        if c.get("error"):
            cells.append("<td class='text-end text-muted'>—</td>")
            continue
        series = (c["metrics"] or {}).get(metric_key)
        val = None
        if isinstance(series, Mapping):
            data = series.get("Data") or {}
            if isinstance(data, Mapping):
                val = data.get(period)
                if val is None and data:
                    # fall back to that column's own latest period
                    latest = max(data.keys(), key=lambda k: str(k))
                    val = data.get(latest)
        cells.append(f"<td class='text-end'>{fmt_value(val)}</td>")
    return f"<tr><td>{label_html}</td><td class='text-end small text-muted'>{period_html}</td>{''.join(cells)}</tr>"


def _latest_period(metric_key: str, columns: list[dict]) -> str:
    latest = ""
    for c in columns:
        series = (c["metrics"] or {}).get(metric_key)
        if not isinstance(series, Mapping):
            continue
        data = series.get("Data") or {}
        if isinstance(data, Mapping) and data:
            cand = max(str(k) for k in data.keys())
            if cand > latest:
                latest = cand
    return latest


def _safe_int(v: Any) -> int:
    try:
        return int(v)
    except (TypeError, ValueError):
        return 0


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">stockComparison</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p>
    <p class="text-muted small mb-0">model=<code>{_h(block.model or '-')}</code></p>
  </div>
</div>
"""
