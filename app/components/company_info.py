"""companyInfo renderer — covers tab 5 (1 block)."""
from __future__ import annotations

from typing import Any, Mapping

from app.client import UanalyzeClient
from app.components import register
from app.layout import Block

# Manual zh-tw labels for CompanyInfo dataset (no ChineseAccount mapping in payload).
LABEL: dict[str, str] = {
    "CompanyNameChinese": "公司名稱",
    "CompanyNameEnglish": "英文名稱",
    "Sector": "產業",
    "SubSector": "細產業",
    "CompanyAddress": "公司地址",
    "Chairman": "董事長",
    "CEO": "總經理",
    "Speaker": "發言人",
    "DeputySpeaker": "代理發言人",
    "Phone": "電話",
    "Fax": "傳真",
    "Website": "公司網站",
    "Email": "電子郵件",
    "EstablishmentDate": "成立日期",
    "ListingDate": "上市日期",
    "ListedExchange": "上市市場",
    "PaidInCapital": "實收資本額",
    "CommonStockOutstanding": "普通股股數",
    "MarketCap": "市值",
    "DividendDeclared": "股利政策",
    "FinancialReportingPeriod": "財報年度",
    "AccountingFirm": "會計事務所",
    "Auditor": "簽證會計師",
    "BusinessScope": "營業項目",
    "MainProducts": "主要產品",
    "MainMarkets": "主要市場",
}


@register("companyInfo")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    if not block.model:
        return _err(block, "missing model")
    try:
        payload = client.get_dataset(block.model, stock_id)
    except Exception as e:
        return _err(block, f"fetch failed: {e}")

    data = payload.get("data") or {}
    fields = data.get("data") or {}
    if not isinstance(fields, Mapping) or not fields:
        return _err(block, "company info payload empty")

    items = []
    for key, value in fields.items():
        label = LABEL.get(key, key)
        items.append(
            f"<div class='col-md-6 col-lg-4 mb-2'>"
            f"  <div class='text-muted small'>{_h(label)}</div>"
            f"  <div>{_h_value(value)}</div>"
            f"</div>"
        )

    title = block.name
    if data.get("stock_name") and data.get("stock_code"):
        title = f"{block.name} — {data['stock_name']} ({data['stock_code']})"

    return f"""
<div class="card block-card company-info-block">
  <div class="card-header d-flex justify-content-between align-items-center">
    <strong>{_h(title)}</strong>
    <small class="text-muted">companyInfo · {_h(block.model)}</small>
  </div>
  <div class="card-body">
    <div class="row">{''.join(items)}</div>
  </div>
</div>
"""


def _h(s: Any) -> str:
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                  .replace('"', "&quot;"))


def _h_value(v: Any) -> str:
    if v in (None, ""):
        return "<span class='text-muted'>—</span>"
    if isinstance(v, (int, float)):
        return f"{v:,}" if isinstance(v, int) else f"{v}"
    s = str(v).strip()
    # Detect URLs / emails for nicer presentation
    if s.startswith(("http://", "https://")):
        return f"<a href='{_h(s)}' target='_blank' rel='noopener'>{_h(s)}</a>"
    if "@" in s and "." in s and " " not in s:
        return f"<a href='mailto:{_h(s)}'>{_h(s)}</a>"
    return _h(s)


def _err(block: Block, msg: str) -> str:
    return f"""
<div class="card block-card border-warning">
  <div class="card-header"><strong>{_h(block.name)}</strong>
    <span class="badge bg-warning text-dark ms-2">companyInfo</span>
  </div>
  <div class="card-body"><p class="text-warning small mb-0">{_h(msg)}</p></div>
</div>
"""
