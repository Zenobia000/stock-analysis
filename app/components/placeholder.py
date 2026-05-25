"""Placeholder renderer — shown for any block type we haven't implemented yet.

Displays the block metadata + (if data was fetched) a raw JSON preview so the
user can see what shape the dataset has before we write a proper renderer.
"""
from __future__ import annotations

import json

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block


@register("__placeholder__")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    data_preview = ""
    if block.model and not block.model.startswith("article/"):
        try:
            d = client.get_dataset(block.model, stock_id)
            preview = json.dumps(d, ensure_ascii=False)[:2000]
            data_preview = f"<details><summary>raw response (first 2KB)</summary><pre>{_h(preview)}</pre></details>"
        except Exception as e:
            data_preview = f"<p class='text-danger'>data fetch failed: {_h(str(e))}</p>"
    return f"""
<div class="card block-card placeholder">
  <div class="card-header d-flex justify-content-between">
    <strong>{_h(block.name)}</strong>
    <span class="badge bg-secondary">TODO: {_h(block.type or 'unknown')}</span>
  </div>
  <div class="card-body">
    <p class="text-muted small mb-2">
      model=<code>{_h(block.model or '-')}</code>
      &nbsp;column=<code>{_h(block.column or '-')}</code>
    </p>
    {data_preview}
  </div>
</div>
"""


def _h(s: str) -> str:
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
              .replace('"', "&quot;"))
