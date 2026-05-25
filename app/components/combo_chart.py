"""comboChart renderer — covers tabs 21,22,23,25 (4 blocks).

Response shape (cronjob /data_fetch/api/<Model>/<StockId>):

    data.data = {
        <section_key>: {
            Style: "title", ChineseAccount: ..., Order: ...,
            Child: {
                <row_key>: {
                    Style: "combo" | "column" | "line",
                    ChineseAccount: ..., Order: ..., UnitRef: ...,
                    # combo row:
                    Combo: { <series_key>: { Style, ChineseAccount, UnitRef, PeriodData: {<period>: val} } }
                    # leaf row:
                    PeriodData: { <period>: val }
                }
            }
        }
    }

Rendered as:
  - Block card with title
  - Per section: h6 heading
    - Compact table (last N periods × rows)
    - <details> per row containing a small Plotly trend chart
"""
from __future__ import annotations

import json
from typing import Any, Iterable, Mapping

import plotly.graph_objects as go

from app.client import UanalyzeClient
from app.components import register
from app.components.chart import STYLE_MAP, _parse_period, _to_float
from app.labels import fmt_value, period_display
from app.layout import Block

# How many recent periods to show in the section summary table.
RECENT_N = 8


@register("comboChart")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = (payload.get("data") or {})
    sections = data.get("data") or {}
    if not isinstance(sections, Mapping) or not sections:
        return _err(block, "comboChart payload has no sections")

    ordered_sections = _sorted_by_order(sections.items())

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    body_parts: list[str] = []
    for sec_key, sec in ordered_sections:
        if not isinstance(sec, Mapping):
            continue
        body_parts.append(_render_section(block.model, stock_id, sec_key, sec))

    note = (data.get("Note") or "").strip()
    note_html = f"<div class='small text-muted mt-2'>{_h(note)}</div>" if note else ""

    return f"""
<div class="card block-card combo-chart-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">comboChart · {_h(block.model)}</small>
  </div>
  <div class="card-body">
    {''.join(body_parts)}
    {note_html}
  </div>
</div>
"""


def _render_section(model: str, stock_id: str, sec_key: str, sec: Mapping[str, Any]) -> str:
    sec_title = sec.get("ChineseAccount") or sec_key
    children = sec.get("Child") or {}
    if not isinstance(children, Mapping) or not children:
        return f"<h6 class='mt-3 mb-2'>{_h(sec_title)}</h6><p class='small text-muted'>(無項目)</p>"

    rows = _sorted_by_order(children.items())
    period_universe = _gather_periods(rows)
    recent = period_universe[:RECENT_N]
    head_cells = "".join(f"<th class='text-end'>{_h(period_display(p))}</th>" for p in recent)

    body_rows: list[str] = []
    for row_key, row in rows:
        if not isinstance(row, Mapping):
            continue
        body_rows.append(_render_row(model, stock_id, sec_key, row_key, row, recent))

    return f"""
<h6 class='mt-3 mb-2'>{_h(sec_title)}</h6>
<div class='table-responsive'>
  <table class='table table-sm combo-section-table mb-0'>
    <thead class='table-light'>
      <tr><th style='min-width:180px;'>項目</th>{head_cells}</tr>
    </thead>
    <tbody>{''.join(body_rows)}</tbody>
  </table>
</div>
"""


def _render_row(
    model: str,
    stock_id: str,
    sec_key: str,
    row_key: str,
    row: Mapping[str, Any],
    recent_periods: list[str],
) -> str:
    name = row.get("ChineseAccount") or row_key
    unit = (row.get("UnitRef") or "").strip("()")
    name_label = name + (f"  <small class='text-muted'>({unit})</small>" if unit else "")

    # Collect series for the chart + the headline series for the table row.
    series_list = list(_extract_series(row))
    if not series_list:
        empty_cells = "".join("<td class='text-end text-muted'>-</td>" for _ in recent_periods)
        return f"<tr><td>{_h(name)}</td>{empty_cells}</tr>"

    # Headline values: first series (the bar/column in a combo) — present in the row.
    headline = series_list[0]
    period_data = headline["data"]
    cells = "".join(
        f"<td class='text-end'>{fmt_value(period_data.get(p))}</td>"
        for p in recent_periods
    )

    chart_id = f"cc-{abs(hash((model, stock_id, sec_key, row_key)))}"
    fig_json = json.dumps(
        _figure_for_series(name, series_list).to_plotly_json(),
        default=str, ensure_ascii=False,
    )
    detail_html = f"""
<tr class='combo-chart-row'>
  <td colspan='{len(recent_periods) + 1}' class='p-0'>
    <details>
      <summary class='small text-muted px-2 py-1'>展開趨勢圖</summary>
      <div id='{chart_id}' style='width:100%;height:240px;'></div>
      <script>
        (function(){{
          var fig={fig_json};
          Plotly.newPlot('{chart_id}', fig.data, fig.layout, {{responsive:true, displaylogo:false}});
        }})();
      </script>
    </details>
  </td>
</tr>
"""

    return (
        f"<tr><td>{name_label}</td>{cells}</tr>"
        f"{detail_html}"
    )


def _extract_series(row: Mapping[str, Any]) -> Iterable[dict]:
    """Yield {name, style, unit, data: {period: float|None}} dicts for one row.

    Two cases:
      - row has `Combo`: multiple series live under `row['Combo'][key]`.
      - row has `PeriodData`: the row itself is a single series.
    """
    combo = row.get("Combo")
    if isinstance(combo, Mapping) and combo:
        for sk, sv in combo.items():
            if not isinstance(sv, Mapping):
                continue
            pd = sv.get("PeriodData") or sv.get("Data") or {}
            if not isinstance(pd, Mapping):
                continue
            yield {
                "name": sv.get("ChineseAccount") or sk,
                "style": sv.get("Style") or "line",
                "unit": (sv.get("UnitRef") or "").strip("()"),
                "data": pd,
            }
        return

    pd = row.get("PeriodData") or row.get("Data")
    if isinstance(pd, Mapping) and pd:
        yield {
            "name": row.get("ChineseAccount") or "value",
            "style": row.get("Style") or "column",
            "unit": (row.get("UnitRef") or "").strip("()"),
            "data": pd,
        }


def _figure_for_series(title: str, series_list: list[dict]) -> go.Figure:
    fig = go.Figure()
    units = {s["unit"] for s in series_list if s["unit"]}
    needs_secondary = len(units) > 1
    primary_unit = next(iter(units), "")

    for s in series_list:
        kind, mode = STYLE_MAP.get(s["style"], ("scatter", "lines"))
        pairs = sorted(s["data"].items(), key=lambda kv: str(kv[0]))
        xs = [_parse_period(k) for k, _ in pairs]
        ys = [_to_float(v) for _, v in pairs]
        label = s["name"] + (f" ({s['unit']})" if s["unit"] else "")
        if kind == "bar":
            tr = go.Bar(x=xs, y=ys, name=label)
        else:
            tr = go.Scatter(x=xs, y=ys, name=label, mode=mode or "lines")
        if needs_secondary and s["unit"] and s["unit"] != primary_unit:
            tr.update(yaxis="y2")
        fig.add_trace(tr)

    fig.update_layout(
        title={"text": title, "x": 0, "font": {"size": 12}},
        margin=dict(l=30, r=30, t=30, b=30),
        height=240,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        yaxis=dict(title=primary_unit) if primary_unit else None,
    )
    if needs_secondary:
        fig.update_layout(yaxis2=dict(
            title=", ".join(sorted(u for u in units if u != primary_unit)),
            overlaying="y", side="right", showgrid=False,
        ))
    return fig


def _gather_periods(rows: list[tuple[str, Any]]) -> list[str]:
    """Union of every period key across all series in the section, sorted descending."""
    keys: set[str] = set()
    for _, row in rows:
        if not isinstance(row, Mapping):
            continue
        for s in _extract_series(row):
            keys.update(str(k) for k in s["data"].keys())
    return sorted(keys, reverse=True)


def _sorted_by_order(items: Iterable[tuple[str, Any]]) -> list[tuple[str, Any]]:
    def order(kv: tuple[str, Any]) -> int:
        v = kv[1]
        if isinstance(v, Mapping):
            try:
                return int(v.get("Order") or 0)
            except (TypeError, ValueError):
                return 0
        return 0
    return sorted(items, key=order)


def _h(s: str) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">comboChart</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p>
    <p class="text-muted small mb-0">model=<code>{_h(block.model or '-')}</code></p>
  </div>
</div>
"""
