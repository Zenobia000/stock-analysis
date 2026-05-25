# Rebuild Runbook — 怎麼把這專案跑起來

> 對應 WBS 4.3.1。最後更新:2026-05-25。

---

## 0. 環境

* Python 3.11(`pyproject.toml` 鎖定),Poetry 管套件
* Windows 11 / WSL Ubuntu / macOS 都可
* Playwright(只給登入 + Phase 4 verify 用)

---

## 1. 安裝

```powershell
cd D:\python_workspace\發財\stock_analysis
poetry install
poetry run playwright install chromium    # 只首次需要
```

---

## 2. 登入(取 cookies)

uanalyze 站需要登入,所有 cronjob endpoint 都要帶有效 session cookies。

```powershell
poetry run python scripts/login.py
```

* 會開無頭瀏覽器到 https://pro.uanalyze.com.tw/lab/login
* 自動把帳密代入(由 `.env` 提供 `UA_EMAIL` / `UA_PASSWORD`)
* 成功後寫入 `storage_state.json`
* 24h~7d 後 cookie 過期,跑 `login.py` 即可重新拿

> **`.env` 範例**
> ```
> UA_EMAIL=xxx@example.com
> UA_PASSWORD=xxxx
> DEFAULT_STOCK_ID=1101
> ```

---

## 3. 啟動 dashboard

```powershell
poetry run uvicorn app.main:app --reload --port 8000
```

* 開 http://127.0.0.1:8000 → 自動 redirect 到第一個 tab(`/tab/tumdpro`)
* 上方 stock-bar 可換股票代號(4~6 碼);切換後寫入 cookie + localStorage「最近輸入」
* 31 個 tab 一字排開,點任一即 lazy-load 該 tab 的 block
* 每個 block 進視口才打 API,所以即使一個 tab 有 30 張卡也不會卡

---

## 4. 資料更新

### 4.1 重新抓 layout(tab 增減 / block 順序變)

```powershell
poetry run python scripts/probe_dashboard.py            # 抓 tab list
poetry run python scripts/deep_scan.py                  # 抓每 tab DOM + network
poetry run python scripts/extract_blocks.py             # 算出 blocks_per_tab.json
```

* 三步跑完 `app/layout.py` 會自動讀新版 `blocks_per_tab.json`(重啟 uvicorn 即可)。
* 若新 tab 有 block 的 `type` 是空字串,先看 `scripts/fix_missing_configs.py` 的模式補,或在 `blocks_per_tab.json` 直接 patch(已有先例:tab 8 EPS法人預估 → industryEventLabel)。

### 4.2 清快取

cronjob 資料有 TTL,平常不用手動清。要強制重抓:

```powershell
Remove-Item .cache\* -Force
```

---

## 5. 加新 block type

1. 在 `app/components/` 新建檔(取個 snake_case 名,例 `dividend_calendar.py`)
2. 用 `@register("type_name_from_api")` 裝飾 render function
3. 在 `app/components/__init__.py` 加 `from app.components import dividend_calendar  # noqa: F401,E402`
4. 重啟 server,該 type 的 block 自動套用新 renderer

```python
# app/components/dividend_calendar.py
from app.client import UanalyzeClient
from app.components import register
from app.layout import Block

@register("dividendCalendar")
def render(block: Block, stock_id: str, client: UanalyzeClient) -> str:
    payload = client.get_dataset(block.model, stock_id)
    # ... build html ...
    return f"<div class='card block-card'><div class='card-body'>...</div></div>"
```

範本可看 `news.py`(簡單 list)、`combo_chart.py`(複雜樹狀)、`kline.py`(Plotly subplot)。

---

## 6. Debug

### 6.1 看 render 日誌

`logs/render.log`(2MB rotating,保留 3 份)

```
2026-05-25 17:51:01,694 [INFO]  uanalyze.render: block_ok type=score model=A0015Score stock=1101 elapsed_ms=9.1
2026-05-25 17:52:03,210 [ERROR] uanalyze.render: block_err type=chart model=XYZ stock=2330 err=KeyError('Data') ...traceback...
```

### 6.2 單獨點某 block 看 HTML

```
http://127.0.0.1:8000/api/block/{tab_index}/{block_idx}?stock_id=1101
```

### 6.3 看 raw cronjob 回應

```
http://127.0.0.1:8000  → 點 tab → 看右上 「dataset · <Model>」
poetry run python -c "from app.client import UanalyzeClient; import json; print(json.dumps(UanalyzeClient().get_dataset('IncomeStatement','1101'), ensure_ascii=False, indent=2)[:3000])"
```

### 6.4 全 266 block smoke

```powershell
$env:PYTHONIOENCODING='utf-8'
poetry run python -c @'
from fastapi.testclient import TestClient
from app.main import app
from app.layout import load_tabs
c = TestClient(app)
ok=warn=err=0
for t in load_tabs():
    for idx, b in enumerate(t.sorted_blocks):
        r = c.get(f"/api/block/{t.index}/{idx}?stock_id=1101")
        if "border-danger" in r.text: err+=1
        elif "border-warning" in r.text: warn+=1
        else: ok+=1
print(f"ok={ok} warn={warn} err={err}")
'@
```

### 6.5 cookie 過期

API 變 401 / 403 → 重跑 `scripts/login.py`。

---

## 7. Phase 4 verify_rebuild

```powershell
poetry run uvicorn app.main:app --port 8000    # 一個 shell
# 另一個 shell:
poetry run python scripts/verify_rebuild.py --stock 1101 --base http://127.0.0.1:8000
```

* CLI flags:`--stock`、`--only 5,12,20`(只跑指定 tab)、`--resume`、`--reset`、`--tab-timeout`、`--goto-timeout`、`--base`
* 第一次 Ctrl+C = 跑完當前 tab 後停;第二次 Ctrl+C = 硬中止
* 結果:`output/verify/report.partial.jsonl` + 截圖

---

## 8. 對外部署(Phase 5,選做)

> 目前定位:**僅自用**,不對外。不建議公開。

若要部署:
* 5.1 Dockerfile + compose(cookie 用 volume)
* 5.2 排程 Playwright 自動重登
* 5.3 預熱熱門股 + 熱門 tab
* 5.4 加自家帳號驗證

法律與 TOS 風險見 `wbs.md` R6。
