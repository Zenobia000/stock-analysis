"""eventLabelKLine renderer — covers tabs 1,2,3,9,10 (11 blocks).

Same OHLCV envelope as `kLine` (mapping + refline) but adds:
  - `Line`:    overlay series (TUMD lines: 當日空守、當日多攻, etc.)
  - `tooltips`: weekly/monthly support/resistance points to plot as markers

We reuse `kline._extract_ohlcv`. Overlays are appended as dashed/solid lines
on the price panel; tooltip series render as scatter markers.
"""
from __future__ import annotations

import json
from typing import Any, Mapping

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from app.client import UanalyzeClient
from app.components import register
from app.components.kline import (
    KLINE_DEFAULT_WINDOW, _extract_ohlcv, _figure_card, _parse_ymd, _to_float,
)
from app.layout import Block


@register("eventLabelKLine")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    mapping = data.get("mapping") or {}
    refline = data.get("refline") or {}
    line = data.get("Line") or {}
    tooltips = data.get("tooltips") or {}

    if not isinstance(inner, Mapping) or not isinstance(mapping, Mapping):
        return _err(block, "payload missing data/mapping")
    ohlc = _extract_ohlcv(inner, mapping)
    if not ohlc:
        return _err(block, "OHLC empty")

    has_volume = bool(ohlc.get("volume"))
    fig = make_subplots(
        rows=2 if has_volume else 1, cols=1, shared_xaxes=True,
        row_heights=[0.78, 0.22] if has_volume else [1.0],
        vertical_spacing=0.03,
    )

    fig.add_trace(
        go.Candlestick(
            x=ohlc["dates"], open=ohlc["open"], high=ohlc["high"],
            low=ohlc["low"], close=ohlc["close"], name="K",
            increasing_line_color="#d62728", decreasing_line_color="#2ca02c",
            showlegend=False,
        ),
        row=1, col=1,
    )

    date_set = set(ohlc["dates"])
    # MA refline overlays — solid thin lines
    _add_overlay_series(fig, refline, date_set, dash=None, width=1)
    # TUMD Line series — solid coloured lines (highlight)
    _add_overlay_series(fig, line, date_set, dash=None, width=1.5)
    # tooltip series — dashed thin
    _add_overlay_series(fig, tooltips, date_set, dash="dot", width=1)

    if has_volume:
        colors = [
            "#d62728" if (c is not None and o is not None and c >= o) else "#2ca02c"
            for c, o in zip(ohlc["close"], ohlc["open"])
        ]
        fig.add_trace(
            go.Bar(x=ohlc["dates"], y=ohlc["volume"], name="量",
                   marker_color=colors, showlegend=False),
            row=2, col=1,
        )

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    fig.update_layout(
        title={"text": title, "x": 0, "font": {"size": 14}},
        margin=dict(l=40, r=40, t=40, b=30),
        height=580,
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                    font=dict(size=10)),
    )

    return _figure_card("eventLabelKLine", block.model, title, fig)


def _add_overlay_series(
    fig: go.Figure, series_dict: Any, date_filter: set, dash: str | None, width: float,
) -> None:
    if not isinstance(series_dict, Mapping):
        return
    for key, ser in series_dict.items():
        if not isinstance(ser, Mapping):
            continue
        d = ser.get("Data") or {}
        if not isinstance(d, Mapping) or not d:
            continue
        label = ser.get("ChineseAccount") or ser.get("EnglishAccount") or key
        unit = (ser.get("UnitRef") or "").strip("()")
        pairs = sorted(((str(k), _to_float(v)) for k, v in d.items()), key=lambda kv: kv[0])
        xs = []
        ys = []
        for k, v in pairs:
            day = _parse_ymd(k)
            if day not in date_filter:
                continue
            xs.append(day)
            ys.append(v)
        if not xs:
            continue
        line_kwargs: dict[str, Any] = {"width": width}
        if dash:
            line_kwargs["dash"] = dash
        fig.add_trace(
            go.Scatter(
                x=xs, y=ys, name=f"{label}" + (f" ({unit})" if unit else ""),
                mode="lines", line=line_kwargs,
            ),
            row=1, col=1,
        )


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">eventLabelKLine</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p>
    <p class="text-muted small mb-0">model=<code>{_h(block.model or '-')}</code></p>
  </div>
</div>
"""


# Silence pyright on imports we only need for re-export side effects
_ = (json, go, make_subplots, KLINE_DEFAULT_WINDOW)
