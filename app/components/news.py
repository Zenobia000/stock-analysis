"""news renderer — covers tabs 5,8,9,10 (4 blocks)."""
from __future__ import annotations

from typing import Any

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block


@register("news")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    model = block.model or "News"
    try:
        payload = client.get_dataset(model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    items = (payload.get("data") or {}).get("data") or []
    notice = (payload.get("data") or {}).get("notice") or ""

    if not isinstance(items, list) or not items:
        body = "<p class='text-muted small mb-0'>(無新聞)</p>"
    else:
        rows = []
        for it in items[:50]:
            if not isinstance(it, dict):
                continue
            title = it.get("title") or it.get("Title") or "(無標題)"
            date = it.get("date") or it.get("Date") or ""
            link = it.get("link") or it.get("Link") or ""
            link_html = (
                f"<a href='{_h(link)}' target='_blank' rel='noopener'>{_h(title)}</a>"
                if link else _h(title)
            )
            rows.append(
                f"<li class='list-group-item d-flex justify-content-between align-items-start'>"
                f"  <div class='me-2'>{link_html}</div>"
                f"  <small class='text-muted text-nowrap'>{_h(date)}</small>"
                f"</li>"
            )
        body = f"<ul class='list-group list-group-flush'>{''.join(rows)}</ul>"

    notice_html = (
        f"<div class='small text-muted mt-2'>{_h(notice)}</div>" if notice else ""
    )

    return f"""
<div class="card block-card news-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(block.name)}</strong>
    <small class="text-muted">news · {_h(model)}</small>
  </div>
  <div class="card-body p-0" style="max-height:520px;overflow:auto;">{body}</div>
  {notice_html}
</div>
"""


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">news</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
