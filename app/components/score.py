"""score + selection renderers — covers tabs 1,2 (4 blocks total).

score: A0015Score / A0015_1Score — dict of indicator series, each with
  Data: {period: numeric}. Latest period's value is the headline.
selection: A0015Rankings / A0015_1Rankings — dict of indicator series, each
  with Data that may be a scalar (0/1 flag) OR a list of {stock_code,...}.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.labels import fmt_value
from app.layout import Block


@register("score")
def render_score(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "score", "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, "score", f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    if not isinstance(inner, Mapping) or not inner:
        return _err(block, "score", "score payload empty")

    cards: list[str] = []
    for key, series in _ordered(inner):
        if not isinstance(series, Mapping):
            continue
        label = series.get("ChineseAccount") or series.get("EnglishAccount") or key
        unit = (series.get("UnitRef") or "").strip("()")
        explanation = (series.get("Explanation") or "").strip()
        series_data = series.get("Data") or {}
        latest_val: Any = None
        latest_period = ""
        if isinstance(series_data, Mapping) and series_data:
            latest_period = max(series_data.keys(), key=lambda k: str(k))
            latest_val = series_data.get(latest_period)
        cards.append(_score_card(label, latest_val, unit, latest_period, explanation))

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card score-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">score · {_h(block.model)}</small>
  </div>
  <div class="card-body">
    <div class="row g-2">{''.join(cards)}</div>
  </div>
</div>
"""


@register("selection")
def render_selection(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "selection", "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, "selection", f"fetch failed: {e}")

    data = payload.get("data") or {}
    inner = data.get("data") or {}
    if not isinstance(inner, Mapping) or not inner:
        return _err(block, "selection", "selection payload empty")

    items: list[str] = []
    for key, series in _ordered(inner):
        if not isinstance(series, Mapping):
            continue
        label = series.get("ChineseAccount") or key
        value = series.get("Data")
        items.append(_selection_row(label, value))

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card selection-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">selection · {_h(block.model)}</small>
  </div>
  <div class="card-body">
    <ul class="list-group list-group-flush">{''.join(items)}</ul>
  </div>
</div>
"""


def _ordered(inner: Mapping[str, Any]) -> list[tuple[str, Any]]:
    def order(kv: tuple[str, Any]) -> int:
        v = kv[1]
        if isinstance(v, Mapping):
            try:
                return int(v.get("Order") or 0)
            except (TypeError, ValueError):
                return 0
        return 0
    return sorted(inner.items(), key=order)


def _score_card(label: str, val: Any, unit: str, period: str, explanation: str) -> str:
    val_html = (
        f"<span class='text-muted'>—</span>" if val in (None, "") else _h(fmt_value(val))
    )
    title_attr = f" title='{_h(explanation)}'" if explanation else ""
    period_html = (
        f"<small class='text-muted ms-2'>{_h(_period_compact(period))}</small>"
        if period else ""
    )
    return f"""
<div class='col-6 col-md-4 col-lg-3'{title_attr}>
  <div class='border rounded p-2 h-100'>
    <div class='small text-muted text-truncate'>{_h(label)}</div>
    <div class='fs-5 fw-bold'>{val_html}{f" <small class='text-muted fw-normal'>{_h(unit)}</small>" if unit else ''}</div>
    {period_html}
  </div>
</div>
"""


def _selection_row(label: str, value: Any) -> str:
    badge = ""
    extra = ""
    if isinstance(value, list):
        if not value:
            badge = "<span class='badge bg-light text-muted'>無</span>"
        else:
            badge = f"<span class='badge bg-primary'>{len(value)} 檔</span>"
            samples = [str(x.get("stock_code", x)) if isinstance(x, dict) else str(x) for x in value[:8]]
            extra = (
                "<div class='small text-muted mt-1'>" + ", ".join(_h(s) for s in samples)
                + ("…" if len(value) > 8 else "") + "</div>"
            )
    elif isinstance(value, (int, float)):
        if value:
            badge = f"<span class='badge bg-danger'>命中 ({fmt_value(value)})</span>"
        else:
            badge = "<span class='badge bg-light text-muted'>未命中</span>"
    elif value in (None, ""):
        badge = "<span class='badge bg-light text-muted'>—</span>"
    else:
        badge = f"<span class='badge bg-secondary'>{_h(value)}</span>"

    return (
        f"<li class='list-group-item d-flex flex-column'>"
        f"  <div class='d-flex justify-content-between align-items-center'>"
        f"    <span>{_h(label)}</span>{badge}"
        f"  </div>{extra}"
        f"</li>"
    )


def _period_compact(p: Any) -> str:
    s = str(p)
    if len(s) == 8 and s.isdigit():
        return f"{s[:4]}/{s[4:6]}/{s[6:8]}"
    if len(s) == 6 and s.isdigit():
        return f"{s[:4]}/{s[4:6]}"
    return s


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
