"""chip renderer — covers tabs 9,10,11 (3 blocks).

Payload is a flat dict of scalar metrics named `*_latestonly`. We render each
as a coloured badge showing the metric label + value. Positive/negative net
trade values get red/green colour based on sign (TW convention).
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.labels import fmt_value
from app.layout import Block

# Human labels for the FundFlow_InstitutionalInvestors keys observed in cache.
LABEL: dict[str, str] = {
    "QFIITradingNetshares_ConsecutiveBuyOrSell_latestonly": "外資連續買賣超日數",
    "LocalFundTradingNetshares_ConsecutiveBuyOrSell_latestonly": "投信連續買賣超日數",
    "ProprietaryTradingNetshares_Total_ConsecutiveBuyOrSell_latestonly": "自營商連續買賣超日數",
    "Big3TradingNetshares_latestonly": "三大法人當日買賣超(股)",
    "Big3TradingNetshares_Cumulative_5D_latestonly": "三大法人 5 日累計",
    "Big3TradingNetshares_Cumulative_10D_latestonly": "三大法人 10 日累計",
    "Big3TradingNetshares_Cumulative_20D_latestonly": "三大法人 20 日累計",
    "Big3TradingNetshares_Cumulative_60D_latestonly": "三大法人 60 日累計",
    "Big3TradingNetshares_Cumulative_120D_latestonly": "三大法人 120 日累計",
    "Big3TradingNetshares_Cumulative_240D_latestonly": "三大法人 240 日累計",
    "Big3TradingNetshares_Cumulative_1D_AsofTotalShares_latestonly": "當日佔流通(%)",
    "Big3TradingNetshares_Cumulative_5D_AsofTotalShares_latestonly": "5 日佔流通(%)",
    "Big3TradingNetshares_Cumulative_10D_AsofTotalShares_latestonly": "10 日佔流通(%)",
    "Big3TradingNetshares_Cumulative_20D_AsofTotalShares_latestonly": "20 日佔流通(%)",
    "Big3TradingNetshares_Cumulative_60D_AsofTotalShares_latestonly": "60 日佔流通(%)",
    "Big3TradingNetshares_Cumulative_120D_AsofTotalShares_latestonly": "120 日佔流通(%)",
    "Big3TradingNetshares_Cumulative_240D_AsofTotalShares_latestonly": "240 日佔流通(%)",
}


@register("chip")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    if not isinstance(inner, Mapping) or not inner:
        return _err(block, "chip payload empty")

    chips = []
    for key, val in inner.items():
        label = LABEL.get(key) or str(key)
        chips.append(_chip_html(label, val))

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card chip-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">chip · {_h(block.model)}</small>
  </div>
  <div class="card-body d-flex flex-wrap gap-2">{''.join(chips)}</div>
</div>
"""


def _chip_html(label: str, val: Any) -> str:
    bg = "bg-secondary"
    try:
        f = float(val)
        if f > 0:
            bg = "bg-danger"  # TW convention: red = up / 買超
        elif f < 0:
            bg = "bg-success"  # green = down / 賣超
    except (TypeError, ValueError):
        pass
    return (
        f"<div class='d-inline-flex align-items-center border rounded px-2 py-1'>"
        f"  <span class='small text-muted me-2'>{_h(label)}</span>"
        f"  <span class='badge {bg}'>{_h(fmt_value(val))}</span>"
        f"</div>"
    )


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">chip</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
