"""filterTable2 / industryEventLabel / table — row-major rankings tables.

All three types share the same payload shape:

  data: {
    data: [ {col_key: val, ...}, ... ],
    column_title: [ {col_key: label}, ... ],   # display label per column
    search_column: [...],                       # optional filter hints
    ...
  }

filterTable2: large rankings (up to ~2k rows) with optional client-side filter input.
industryEventLabel: consensus EPS table; same shape.
table: lone block (tab 11) sharing the contract.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.labels import extract_label_map, fmt_value
from app.layout import Block

MAX_ROWS = 500  # cap row count to keep DOM responsive


@register("filterTable2")
def render_filter_table(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    return _render(block, stock_id, client, "filterTable2", searchable=True)


@register("industryEventLabel")
def render_industry_event(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    return _render(block, stock_id, client, "industryEventLabel", searchable=False)


@register("table")
def render_table(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    return _render(block, stock_id, client, "table", searchable=False)


def _render(
    block: Block, stock_id: str, client: UanalyzeClient,
    tag: str, *, searchable: bool,
) -> str:
    if not block.model:
        return _err(block, tag, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, tag, f"fetch failed: {e}")

    data = payload.get("data") or {}
    body = data.get("data")
    label_map = extract_label_map(data)

    if not isinstance(body, list):
        return _err(block, tag, "payload data not a list")

    # Determine column order: prefer column_title ordering, fall back to first row keys
    cols = _column_order(data, body)
    headers = [label_map.get(c, c) for c in cols]

    table_id = f"{tag}-{abs(hash((block.model, stock_id)))}"
    search_html = _search_html(table_id) if searchable and body else ""
    rowcount_html = (
        f"<small class='text-muted'>{len(body)} 列"
        + (f"(顯示前 {MAX_ROWS})" if len(body) > MAX_ROWS else "")
        + "</small>"
    )

    if not body:
        body_html = (
            "<tbody><tr><td colspan='" + str(max(len(cols), 1)) + "'"
            " class='text-center text-muted py-3'>(無資料)</td></tr></tbody>"
        )
    else:
        rows = []
        for r in body[:MAX_ROWS]:
            if not isinstance(r, Mapping):
                continue
            cells = "".join(f"<td class='text-end'>{_fmt(r.get(c))}</td>" for c in cols)
            rows.append(f"<tr>{cells}</tr>")
        body_html = f"<tbody>{''.join(rows)}</tbody>"

    head_cells = "".join(f"<th class='text-end'>{_h(h)}</th>" for h in headers)

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card {tag}-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <div class='d-flex align-items-center gap-2'>
      {rowcount_html}
      <small class="text-muted">{tag} · {_h(block.model)}</small>
    </div>
  </div>
  {search_html}
  <div class="card-body p-0">
    <div class="table-responsive" style="max-height:640px;overflow:auto;">
      <table id="{table_id}" class="table table-sm table-striped table-hover mb-0">
        <thead class="table-light sticky-top"><tr>{head_cells}</tr></thead>
        {body_html}
      </table>
    </div>
  </div>
</div>
"""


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


def _search_html(table_id: str) -> str:
    return f"""
<div class='px-3 py-2 border-bottom'>
  <input type='text' class='form-control form-control-sm'
         placeholder='輸入關鍵字篩選 (依列字串比對)'
         oninput="(function(inp){{
           var q=inp.value.trim().toLowerCase();
           var tb=document.querySelector('#{table_id} tbody');
           if(!tb) return;
           Array.from(tb.rows).forEach(function(r){{
             r.style.display = (!q || r.textContent.toLowerCase().includes(q)) ? '' : 'none';
           }});
         }})(this)">
</div>
"""


def _fmt(v: Any) -> str:
    if v is None or v == "":
        return "-"
    if isinstance(v, str):
        return _h(v)
    return _h(fmt_value(v))


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, tag: str, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">{tag}</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
