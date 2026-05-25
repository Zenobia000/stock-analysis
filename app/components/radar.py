"""radarSelection renderer — covers tabs 9,10 (2 blocks).

The full uanalyze widget lets users tune sliders (RSI band, KD threshold, etc.)
and re-runs the screener against the API. For the rebuild we ship a read-only
view: we fetch with the API's default params, render the current matches
table (using `column_title` for labels), and surface the dropdown options so
the user knows what dimensions are tunable. Tuning is deferred to P2.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.labels import extract_label_map, fmt_value
from app.layout import Block

MAX_ROWS = 200


@register("radarSelection")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = payload.get("data") or {}
    body = data.get("data")
    label_map = extract_label_map(data)
    dropdown = data.get("dropdown") or []
    score = data.get("score")

    cols = _column_order(data, body if isinstance(body, list) else [])
    headers = [label_map.get(c, c) for c in cols]

    rows_html = _rows_html(body, cols)
    dropdown_html = _dropdown_html(dropdown)
    score_html = (
        f"<span class='badge bg-info ms-2'>分數門檻: {_h(score)}</span>"
        if score is not None else ""
    )

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    head_cells = "".join(f"<th class='text-end'>{_h(h)}</th>" for h in headers) or "<th>—</th>"
    rowcount = len(body) if isinstance(body, list) else 0
    rowcount_html = f"<small class='text-muted'>{rowcount} 檔命中</small>"

    return f"""
<div class="card block-card radar-selection-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <div class='d-flex align-items-center gap-2'>
      {score_html}{rowcount_html}
      <small class="text-muted">radarSelection · {_h(block.model)}</small>
    </div>
  </div>
  {dropdown_html}
  <div class="card-body p-0">
    <div class="table-responsive" style="max-height:560px;overflow:auto;">
      <table class="table table-sm table-striped table-hover mb-0">
        <thead class="table-light sticky-top"><tr>{head_cells}</tr></thead>
        {rows_html}
      </table>
    </div>
  </div>
  <div class='card-footer small text-muted'>
    Read-only:條件套用 API 預設;互動式調整留待 P2
  </div>
</div>
"""


def _rows_html(body: Any, cols: list[str]) -> str:
    if not isinstance(body, list) or not body:
        colspan = max(len(cols), 1)
        return (
            f"<tbody><tr><td colspan='{colspan}' class='text-center text-muted py-3'>"
            "(目前無命中個股)</td></tr></tbody>"
        )
    rows = []
    for r in body[:MAX_ROWS]:
        if not isinstance(r, Mapping):
            continue
        cells = "".join(f"<td class='text-end'>{_fmt(r.get(c))}</td>" for c in cols)
        rows.append(f"<tr>{cells}</tr>")
    return f"<tbody>{''.join(rows)}</tbody>"


def _dropdown_html(dropdown: Any) -> str:
    if not isinstance(dropdown, list) or not dropdown:
        return ""
    pills: list[str] = []
    for item in dropdown[:24]:
        if isinstance(item, Mapping):
            label = item.get("label") or item.get("name") or item.get("title") or str(item)
            pills.append(f"<span class='badge bg-light text-dark border'>{_h(label)}</span>")
        else:
            pills.append(f"<span class='badge bg-light text-dark border'>{_h(item)}</span>")
    return (
        "<div class='px-3 py-2 border-bottom small'>"
        "<span class='text-muted me-2'>可調整維度:</span>"
        + " ".join(pills)
        + "</div>"
    )


def _column_order(data: Mapping[str, Any], body: list) -> list[str]:
    ct = data.get("column_title")
    cols: list[str] = []
    seen: set[str] = set()
    if isinstance(ct, list):
        for item in ct:
            if isinstance(item, Mapping):
                for k in item.keys():
                    if k not in seen:
                        cols.append(k)
                        seen.add(k)
    if not cols and body and isinstance(body[0], Mapping):
        for k in body[0].keys():
            if k not in seen:
                cols.append(k)
                seen.add(k)
    return cols


def _fmt(v: Any) -> str:
    if v is None or v == "":
        return "-"
    if isinstance(v, str):
        return _h(v)
    return _h(fmt_value(v))


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">radarSelection</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
