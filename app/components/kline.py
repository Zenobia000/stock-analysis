"""kLine + klineThree renderers — covers tabs 1,2,31 (8 blocks).

Two distinct payload shapes:

kLine (KLine_MA, KLine_Index) — single OHLC panel
  data: {
    data: { <ohlcv_keys>: { ChineseAccount, Data: {YYYYMMDD: float} } },
    mapping: {open, high, low, close, volume: <key>},
    refline: { <ref_key>: { ChineseAccount: "月線", Data: {...} } },
  }

klineThree (KLine_Daily_Weekly_Monthly, TWSE_KLine_Daily_Weekly_Monthly) — three panels
  data: {
    data: {
      Daily:   { DailyOpen: {YYYYMMDD: v}, DailyHigh: {...}, ..., DailyTradingShares: {...} },
      Weekly:  { DailyOpen_Week: {...}, ... },
      Monthly: { DailyOpen_Month: {...}, ... },
    }
  }
  Volume is absent for index variants; we render without it in that case.
"""
from __future__ import annotations

import datetime as dt
import json
from typing import Any, Mapping

import plotly.graph_objects as go
from plotly.subplots import make_subplots

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block

# How many recent trading periods to render by default
KLINE_DEFAULT_WINDOW = 250
KLINE_THREE_WINDOW = 180


# ============================ kLine =========================================

@register("kLine")
def render_kline(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "kLine", "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, "kLine", f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    mapping = data.get("mapping") or {}
    refline = data.get("refline") or {}

    if not isinstance(inner, Mapping) or not isinstance(mapping, Mapping):
        return _err(block, "kLine", "payload missing data/mapping")

    ohlc = _extract_ohlcv(inner, mapping)
    if not ohlc or not ohlc.get("close"):
        return _err(block, "kLine", "OHLC series empty")

    has_volume = bool(ohlc.get("volume"))
    fig = make_subplots(
        rows=2 if has_volume else 1,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.75, 0.25] if has_volume else [1.0],
        vertical_spacing=0.03,
    )

    dates, opens, highs, lows, closes = ohlc["dates"], ohlc["open"], ohlc["high"], ohlc["low"], ohlc["close"]
    cs = go.Candlestick(
        x=dates, open=opens, high=highs, low=lows, close=closes,
        name="K", increasing_line_color="#d62728", decreasing_line_color="#2ca02c",
        showlegend=False,
    )
    fig.add_trace(cs, row=1, col=1)

    # MA overlays
    if isinstance(refline, Mapping):
        for _, ref in refline.items():
            if not isinstance(ref, Mapping):
                continue
            ref_data = ref.get("Data") or {}
            if not isinstance(ref_data, Mapping) or not ref_data:
                continue
            label = ref.get("ChineseAccount") or "MA"
            xs, ys = _series_pairs(ref_data, dates_filter=set(dates))
            if xs:
                fig.add_trace(
                    go.Scatter(x=xs, y=ys, name=label, mode="lines",
                               line=dict(width=1)),
                    row=1, col=1,
                )

    if has_volume:
        vol_dates = ohlc["dates"]
        vols = ohlc["volume"]
        colors = [
            "#d62728" if (c is not None and o is not None and c >= o) else "#2ca02c"
            for c, o in zip(closes, opens)
        ]
        fig.add_trace(
            go.Bar(x=vol_dates, y=vols, name="量",
                   marker_color=colors, showlegend=False),
            row=2, col=1,
        )

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    fig.update_layout(
        title={"text": title, "x": 0, "font": {"size": 14}},
        margin=dict(l=40, r=40, t=40, b=30),
        height=520,
        xaxis_rangeslider_visible=False,
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
    )

    return _figure_card("kLine", block.model, title, fig)


# ============================ klineThree ====================================

@register("klineThree")
def render_kline_three(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "klineThree", "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, "klineThree", f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    if not isinstance(inner, Mapping):
        return _err(block, "klineThree", "payload missing data")

    panels = []
    for label, want in [("日線", "Daily"), ("週線", "Weekly"), ("月線", "Monthly")]:
        sec = inner.get(want)
        if not isinstance(sec, Mapping):
            continue
        ohlc = _extract_ohlcv_from_section(sec)
        if not ohlc or not ohlc.get("close"):
            continue
        panels.append((label, ohlc))

    if not panels:
        return _err(block, "klineThree", "no Daily/Weekly/Monthly panel had data")

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    fig = make_subplots(
        rows=len(panels), cols=1,
        subplot_titles=[lbl for lbl, _ in panels],
        vertical_spacing=0.08,
    )
    for i, (label, ohlc) in enumerate(panels, start=1):
        cs = go.Candlestick(
            x=ohlc["dates"], open=ohlc["open"], high=ohlc["high"],
            low=ohlc["low"], close=ohlc["close"], name=label,
            increasing_line_color="#d62728", decreasing_line_color="#2ca02c",
            showlegend=False,
        )
        fig.add_trace(cs, row=i, col=1)
        # disable mini rangeslider on each subplot
        fig.update_xaxes(rangeslider_visible=False, row=i, col=1)

    fig.update_layout(
        title={"text": title, "x": 0, "font": {"size": 14}},
        margin=dict(l=40, r=40, t=50, b=30),
        height=220 * len(panels) + 60,
        hovermode="x unified",
    )

    return _figure_card("klineThree", block.model, title, fig)


# ============================ helpers =======================================

def _extract_ohlcv(inner: Mapping[str, Any], mapping: Mapping[str, Any]) -> dict | None:
    keys = {role: mapping.get(role) for role in ("open", "high", "low", "close", "volume")}
    if not (keys["open"] and keys["high"] and keys["low"] and keys["close"]):
        return None

    series: dict[str, dict] = {}
    for role, key in keys.items():
        if not key:
            continue
        sec = inner.get(key)
        if isinstance(sec, Mapping):
            data = sec.get("Data") or sec
            if isinstance(data, Mapping):
                series[role] = {str(k): _to_float(v) for k, v in data.items()}

    if not all(role in series for role in ("open", "high", "low", "close")):
        return None

    # Trim to last KLINE_DEFAULT_WINDOW trading days from intersection of keys.
    common = sorted(set(series["close"].keys()))
    common = common[-KLINE_DEFAULT_WINDOW:]
    dates = [_parse_ymd(k) for k in common]

    return {
        "dates": dates,
        "open": [series["open"].get(k) for k in common],
        "high": [series["high"].get(k) for k in common],
        "low": [series["low"].get(k) for k in common],
        "close": [series["close"].get(k) for k in common],
        "volume": (
            [series.get("volume", {}).get(k) for k in common]
            if "volume" in series else []
        ),
    }


def _extract_ohlcv_from_section(sec: Mapping[str, Any]) -> dict | None:
    """For klineThree: roles are inferred by substring on the sub-key name."""
    role_keys: dict[str, str] = {}
    for k in sec.keys():
        ks = str(k)
        ksl = ks.lower()
        if "open" in ksl:
            role_keys.setdefault("open", ks)
        elif "high" in ksl:
            role_keys.setdefault("high", ks)
        elif "low" in ksl:
            role_keys.setdefault("low", ks)
        elif "close" in ksl:
            role_keys.setdefault("close", ks)
        elif "trading" in ksl or "volume" in ksl:
            role_keys.setdefault("volume", ks)

    if not all(r in role_keys for r in ("open", "high", "low", "close")):
        return None

    series = {}
    for role, k in role_keys.items():
        d = sec.get(k)
        # Some payloads wrap in .Data, others embed directly as {date: val}
        if isinstance(d, Mapping) and "Data" in d and isinstance(d["Data"], Mapping):
            d = d["Data"]
        if isinstance(d, Mapping):
            series[role] = {str(kk): _to_float(vv) for kk, vv in d.items()}

    if not all(r in series for r in ("open", "high", "low", "close")):
        return None

    common = sorted(set(series["close"].keys()))[-KLINE_THREE_WINDOW:]
    dates = [_parse_ymd(k) for k in common]
    return {
        "dates": dates,
        "open": [series["open"].get(k) for k in common],
        "high": [series["high"].get(k) for k in common],
        "low": [series["low"].get(k) for k in common],
        "close": [series["close"].get(k) for k in common],
        "volume": (
            [series.get("volume", {}).get(k) for k in common]
            if "volume" in series else []
        ),
    }


def _series_pairs(data: Mapping[str, Any], dates_filter: set | None = None) -> tuple[list, list]:
    pairs = sorted(((str(k), _to_float(v)) for k, v in data.items()), key=lambda kv: kv[0])
    xs: list = []
    ys: list = []
    for k, v in pairs:
        d = _parse_ymd(k)
        if dates_filter is not None and d not in dates_filter:
            continue
        xs.append(d)
        ys.append(v)
    return xs, ys


def _parse_ymd(s: str) -> dt.date | str:
    s = str(s)
    try:
        if len(s) == 8 and s.isdigit():
            return dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
    except ValueError:
        pass
    return s


def _to_float(v: Any) -> float | None:
    if v in (None, "", "-"):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def _figure_card(tag: str, model: str, title: str, fig: go.Figure) -> str:
    fig_id = f"k-{abs(hash((tag, model, title)))}"
    fig_str = json.dumps(fig.to_plotly_json(), default=str, ensure_ascii=False)
    return f"""
<div class="card block-card {tag}-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">{tag} · {_h(model)}</small>
  </div>
  <div class="card-body">
    <div id="{fig_id}" style="width:100%;"></div>
  </div>
</div>
<script>
(function(){{
  var fig = {fig_str};
  Plotly.newPlot('{fig_id}', fig.data, fig.layout, {{responsive: true, displaylogo: false}});
}})();
</script>
"""


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, tag: str, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">{tag}</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p>
    <p class="text-muted small mb-0">model=<code>{_h(block.model or '-')}</code></p>
  </div>
</div>
"""
