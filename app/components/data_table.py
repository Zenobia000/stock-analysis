"""dataTable renderer — covers 29 of 266 blocks.

Two observed shapes:
  (A) Column-major (like chart): data.data = { col_key: { ChineseAccount, Data: {row_key: val} } }
  (B) Row-major: data.data = [ {row_title_center: <period>, raw70004: ..., raw70007: ...} ]

Many also have a metadata block with ChineseAccount mapping for the columns,
stored as a separate dict alongside or inside the response.
"""
from __future__ import annotations

from app.client import UanalyzeClient
from app.components import register
from app.labels import extract_label_map
from app.layout import Block


@register("dataTable")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = payload.get("data", {})
    body = data.get("data")

    rows_html, headers, kind = _build_table(body, data)
    if rows_html is None:
        return _err(block, f"unrecognized table shape (model={block.model})")

    head_html = "".join(f"<th class='text-end'>{_h(str(h))}</th>" for h in headers)
    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card data-table-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">{_h(kind)} · {_h(block.model)}</small>
  </div>
  <div class="card-body p-0">
    <div class="table-responsive" style="max-height:540px;overflow:auto;">
      <table class="table table-sm table-striped table-hover mb-0">
        <thead class="table-light sticky-top"><tr>{head_html}</tr></thead>
        <tbody>{rows_html}</tbody>
      </table>
    </div>
  </div>
</div>
"""


def _build_table(body, top_data: dict) -> tuple[str | None, list, str]:
    label_map = extract_label_map(top_data)

    # (B) row-major
    if isinstance(body, list) and body and isinstance(body[0], dict):
        cols = list(body[0].keys())
        headers = [label_map.get(c, c) for c in cols]
        rows = []
        for r in body[:200]:
            cells = "".join(f"<td class='text-end'>{_fmt(r.get(c))}</td>" for c in cols)
            rows.append(f"<tr>{cells}</tr>")
        return "".join(rows), headers, "row-major"

    # (B') row-major empty list — use column_title to render header + empty notice
    if isinstance(body, list) and not body:
        cols = _cols_from_column_title(top_data)
        if cols:
            headers = [label_map.get(c, c) for c in cols]
            empty = (
                "<tr><td colspan='" + str(len(cols)) + "'"
                " class='text-center text-muted py-3'>(無資料)</td></tr>"
            )
            return empty, headers, "row-major(empty)"

    # (A) column-major (same shape as chart): rotate to row-major for display
    if isinstance(body, dict) and body:
        col_keys = list(body.keys())
        col_labels = [body[k].get("ChineseAccount") or k for k in col_keys]
        # union of row keys (period codes)
        row_keys: set[str] = set()
        for k in col_keys:
            d = body[k].get("Data") or {}
            if isinstance(d, dict):
                row_keys.update(d.keys())
        ordered_rows = sorted(row_keys, reverse=True)[:200]
        headers = ["期別", *col_labels]
        rows = []
        for rk in ordered_rows:
            cells = [f"<td class='text-end'>{_h(rk)}</td>"]
            for k in col_keys:
                d = body[k].get("Data") or {}
                cells.append(f"<td class='text-end'>{_fmt(d.get(rk))}</td>")
            rows.append("<tr>" + "".join(cells) + "</tr>")
        return "".join(rows), headers, "column-major"

    return None, [], "?"


def _cols_from_column_title(top_data: dict) -> list[str]:
    ct = top_data.get("column_title")
    cols: list[str] = []
    if isinstance(ct, list):
        for item in ct:
            if isinstance(item, dict):
                for k in item.keys():
                    if k not in cols:
                        cols.append(k)
    return cols


def _fmt(v) -> str:
    if v is None or v == "":
        return "-"
    if isinstance(v, (int, float)):
        if isinstance(v, float) and v == int(v):
            v = int(v)
        if isinstance(v, int) and abs(v) >= 1000:
            return f"{v:,}"
        return f"{v}"
    return _h(str(v))


def _h(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">dataTable</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
