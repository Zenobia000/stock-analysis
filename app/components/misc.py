"""Small read-only / placeholder renderers.

stockNote (25 blocks): would normally let the user write a markdown note per
  stock; rebuild only exposes read-only view (writes require POST auth flow).
  Note content lives behind /user/lab_setting/radar/stock_note — empty for
  guests / never-noted stocks.

calculator (1 block, tab 24): pure-frontend ex-dividend ref-price calculator;
  no API. We render a minimal form for the canonical formula and leave more
  knobs (round-up rules etc.) to a P2 polish.
"""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block


@register("stockNote")
def render_stock_note(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    note_text = ""
    try:
        payload = client.get_dataset(block.model or "stock_note", stock_id)
        data = payload.get("data") or {}
        body = data.get("data")
        if isinstance(body, str):
            note_text = body
        elif isinstance(body, Mapping):
            for v in body.values():
                if isinstance(v, str) and v.strip():
                    note_text = v
                    break
    except Exception:
        # Not authenticated / never noted — show empty card without erroring out.
        note_text = ""

    body_html = (
        f"<div class='note-body'>{_h(note_text)}</div>"
        if note_text else
        "<p class='small text-muted mb-0'>(尚無筆記。寫入功能留待 P2,請至原站新增。)</p>"
    )

    return f"""
<div class="card block-card stock-note-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(block.name)}</strong>
    <small class="text-muted">stockNote · read-only</small>
  </div>
  <div class="card-body">{body_html}</div>
</div>
"""


@register("calculator")
def render_calculator(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    # tab 24 除權息參考價計算機 — pure form, no payload.
    form_id = f"calc-{abs(hash(block.name))}"
    return f"""
<div class="card block-card calculator-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(block.name)}</strong>
    <small class="text-muted">calculator</small>
  </div>
  <div class="card-body">
    <form id="{form_id}" onsubmit="event.preventDefault();(function(form){{
      var p=parseFloat(form.elements['price'].value)||0;
      var c=parseFloat(form.elements['cash'].value)||0;
      var s=parseFloat(form.elements['stock'].value)||0;
      var ref = (p - c) / (1 + s/10);
      form.querySelector('.result').textContent = isFinite(ref) ? ref.toFixed(2) : '-';
    }})(this)">
      <div class='row g-2'>
        <div class='col-md-4'>
          <label class='form-label small'>除權息前股價</label>
          <input type='number' step='0.01' name='price' class='form-control form-control-sm' required>
        </div>
        <div class='col-md-4'>
          <label class='form-label small'>現金股利 (元/股)</label>
          <input type='number' step='0.01' name='cash' class='form-control form-control-sm' value='0'>
        </div>
        <div class='col-md-4'>
          <label class='form-label small'>股票股利 (元/股)</label>
          <input type='number' step='0.01' name='stock' class='form-control form-control-sm' value='0'>
        </div>
      </div>
      <button type='submit' class='btn btn-sm btn-primary mt-3'>試算</button>
      <span class='ms-3'>參考價:<span class='result fs-5 fw-bold ms-2'>-</span></span>
    </form>
    <p class='small text-muted mt-3 mb-0'>
      公式:(除權息前股價 − 現金股利) ÷ (1 + 股票股利/10)。
      實際開盤參考價請依交易所公告為準。
    </p>
  </div>
</div>
"""


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))
