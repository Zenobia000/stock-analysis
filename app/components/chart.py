"""Generic chart renderer — covers 148 of 266 blocks.

Response shape (cronjob /data_fetch/api/<Model>/<StockId>):
{
  data: {
    stock_code, stock_name, country, type,
    data: {
      <series_key>: {
        ChineseAccount: "月營收", Style: "column" | "line" | "areaspline",
        Order: 1, UnitRef: "(千元)", Explanation: "...",
        Data: { "200201": <value>, ... }
      },
      ...
    },
    display: { <derived_series>: { ... } },
    Note: "..."
  }
}
"""
from __future__ import annotations

import datetime as dt
import json
from typing import Any

import plotly.graph_objects as go

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block


# Map uanalyze Style (Highcharts vocab) -> plotly trace + mode
STYLE_MAP = {
    "line": ("scatter", "lines"),
    "spline": ("scatter", "lines"),
    "areaspline": ("scatter", "lines"),  # filled area
    "area": ("scatter", "lines"),
    "column": ("bar", None),
    "bar": ("bar", None),
    "scatter": ("scatter", "markers"),
    "Display": ("scatter", "lines"),  # derived/projected
}


def _parse_period(key: str) -> dt.date | str:
    """Convert YYYYMM / YYYYMMDD / YYYYQQ key to a date for the X axis."""
    s = str(key)
    try:
        if len(s) == 6 and s.isdigit():
            y, m = int(s[:4]), int(s[4:6])
            if 1 <= m <= 12:
                return dt.date(y, m, 1)
            # quarterly: YYYYQQ where QQ=01..04
            if 1 <= m <= 4:
                return dt.date(y, (m - 1) * 3 + 1, 1)
        if len(s) == 8 and s.isdigit():
            return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
        if len(s) == 4 and s.isdigit():
            return dt.date(int(s), 12, 31)
    except Exception:
        pass
    return s  # fall back to string axis


def _series_traces(series: dict) -> list:
    """Convert one uanalyze series dict to one or more plotly traces."""
    name = series.get("ChineseAccount") or series.get("EnglishAccount") or "series"
    style = series.get("Style") or "line"
    unit = (series.get("UnitRef") or "").strip("()")
    trace_kind, mode = STYLE_MAP.get(style, ("scatter", "lines"))
    data_dict = series.get("Data") or {}
    if not isinstance(data_dict, dict) or not data_dict:
        return []
    # sort by key
    pairs = sorted(data_dict.items(), key=lambda kv: str(kv[0]))
    xs = [_parse_period(k) for k, _ in pairs]
    ys = [_to_float(v) for _, v in pairs]
    label = f"{name}" + (f" ({unit})" if unit else "")
    if trace_kind == "bar":
        return [go.Bar(x=xs, y=ys, name=label)]
    return [go.Scatter(x=xs, y=ys, name=label, mode=mode or "lines")]


def _to_float(v: Any) -> float | None:
    try:
        if v in (None, "", "-"):
            return None
        return float(v)
    except (TypeError, ValueError):
        return None


def _build_figure(block: Block, payload: dict) -> tuple[go.Figure, list[dict]]:
    """Build plotly figure + a list of per-series notes (for legend hint card)."""
    data = payload.get("data", {})
    series_dict = data.get("data", {}) or {}
    display_dict = data.get("display", {}) or {}

    # Combine, with stable order
    all_series = list(series_dict.items()) + list(display_dict.items())
    all_series.sort(key=lambda kv: int(kv[1].get("Order") or 0))

    fig = go.Figure()
    notes: list[dict] = []
    second_axis_units: set[str] = set()

    # Determine if we need a secondary y axis (line series with different unit from bar series)
    unit_set = set()
    for _, s in all_series:
        u = (s.get("UnitRef") or "").strip("()") or ""
        if u:
            unit_set.add(u)
    needs_secondary = len(unit_set) > 1

    primary_unit = next(iter(unit_set), "")

    for skey, series in all_series:
        traces = _series_traces(series)
        unit = (series.get("UnitRef") or "").strip("()") or ""
        use_secondary = needs_secondary and unit != primary_unit
        for tr in traces:
            if use_secondary:
                tr.update(yaxis="y2")
                second_axis_units.add(unit)
            fig.add_trace(tr)
        notes.append({
            "label": series.get("ChineseAccount") or skey,
            "english": series.get("EnglishAccount") or "",
            "style": series.get("Style") or "",
            "unit": unit,
            "explanation": (series.get("Explanation") or "").strip(),
        })

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    fig.update_layout(
        title={"text": title, "x": 0, "font": {"size": 14}},
        margin=dict(l=40, r=40, t=40, b=40),
        height=360,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
        yaxis=dict(title=primary_unit) if primary_unit else None,
    )
    if needs_secondary:
        fig.update_layout(yaxis2=dict(
            title=", ".join(sorted(second_axis_units)),
            overlaying="y", side="right", showgrid=False,
        ))
    return fig, notes


@register("chart")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")
    try:
        fig, notes = _build_figure(block, payload)
    except Exception as e:
        return _err(block, f"figure build failed: {e}")

    # Inline JSON for client-side Plotly.newPlot
    fig_json = fig.to_plotly_json()
    fig_str = json.dumps(fig_json, default=str, ensure_ascii=False)

    block_id = f"chart-{abs(hash((block.model, stock_id)))}"
    hints_html = "".join(
        f"<li><b>{_h(n['label'])}</b>"
        + (f" <code class='text-muted'>{_h(n['english'])}</code>" if n["english"] else "")
        + (f" <span class='badge bg-light text-dark'>{_h(n['unit'])}</span>" if n["unit"] else "")
        + (f"<br><span class='small text-muted'>{_h(n['explanation'])}</span>" if n["explanation"] else "")
        + "</li>"
        for n in notes if n["explanation"] or n["english"]
    )
    hints_block = (
        f"<details class='mt-2'><summary class='small text-muted'>欄位說明 ({len(notes)})</summary>"
        f"<ul class='small'>{hints_html}</ul></details>"
        if hints_html else ""
    )

    note_text = (payload.get("data", {}) or {}).get("Note") or ""
    note_block = (
        f"<div class='small text-muted mt-2'>{_h(note_text)}</div>"
        if note_text else ""
    )

    return f"""
<div class="card block-card chart-block">
  <div class="card-header">
    <strong>{_h(block.name)}</strong>
    <span class="badge bg-light text-dark ms-2">{_h(block.model)}</span>
  </div>
  <div class="card-body">
    <div id="{block_id}" style="width:100%;height:360px;"></div>
    {note_block}
    {hints_block}
  </div>
</div>
<script>
(function(){{
  var fig = {fig_str};
  Plotly.newPlot('{block_id}', fig.data, fig.layout, {{responsive: true, displaylogo: false}});
}})();
</script>
"""


def _h(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">chart</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p>
    <p class="text-muted small mb-0">model=<code>{_h(block.model or '-')}</code></p>
  </div>
</div>
"""
