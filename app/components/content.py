"""content renderer — for article/* blocks (rich-text 教學 / 課程說明) and Company_Introduction."""
from __future__ import annotations

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block


@register("content")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    model = block.model or ""
    title = block.name

    # article/<id> fetches from a different endpoint
    if model.startswith("article/"):
        article_id = model.split("/", 1)[1]
        try:
            payload = client.get_article(article_id)
        except Exception as e:
            return _err(block, f"article fetch failed: {e}")
        html = _extract_article_html(payload)
        if not html:
            return _err(block, "article had no readable body")
        return _card(title, model, html)

    # Otherwise dataset proxy (Company_Introduction, etc.)
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")
    inner = (payload.get("data") or {}).get("data") or payload.get("data") or {}
    if isinstance(inner, dict):
        # First text-like value
        for v in inner.values():
            if isinstance(v, str) and v.strip():
                return _card(title, model, v)
            if isinstance(v, dict):
                for vk in ("Data", "Explanation", "content", "text"):
                    val = v.get(vk)
                    if isinstance(val, str) and val.strip():
                        return _card(title, model, val)
    return _err(block, "no text content found")


def _extract_article_html(payload: dict) -> str | None:
    """Walk article response to find the first non-empty Data string."""
    d = payload.get("data") or {}
    if not isinstance(d, dict):
        return None
    inner = d.get("data") or d
    if isinstance(inner, dict):
        for v in inner.values():
            if isinstance(v, dict) and isinstance(v.get("Data"), str) and v["Data"].strip():
                return v["Data"]
    return None


def _card(title: str, model: str, html: str) -> str:
    return f"""
<div class="card block-card content-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">{_h(model)}</small>
  </div>
  <div class="card-body">{html}</div>
</div>
"""


def _h(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace('"', "&quot;"))


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">content</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
