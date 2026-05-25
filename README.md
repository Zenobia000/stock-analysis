# uanalyze 股泰驛站 rebuild

把 `pro.uanalyze.com.tw/lab/dashboard/tumdpro/*` 全部 31 個 tab / 266 個 block 重建成自家 FastAPI + Plotly 儀表板,只給自己用。

## 狀態

* Phase 3 完成 @ 2026-05-25,266/266 block 全綠
* 詳細達成率 → `docs/phase3_completion.md`
* 怎麼跑起來 → `docs/rebuild_runbook.md`
* WBS 與估時 → `docs/wbs.md`

## 快速起步

```powershell
poetry install
poetry run playwright install chromium     # 首次
poetry run python scripts/login.py         # 寫 storage_state.json
poetry run uvicorn app.main:app --reload --port 8000
```

開 http://127.0.0.1:8000

## 架構一句話

`output/analysis/blocks_per_tab.json`(用 `scripts/extract_blocks.py` 抽出)是 single source of truth → `app/layout.py` 載入 → `app/main.py` 走 htmx lazy load → `app/components/<type>.py` 用 `@register("type")` 註冊 renderer → 共用 `app/labels.py` 處理 raw 編碼 → `app/client.py` 帶 cookies 打 cronjob 並磁碟快取。

要加新 block type,新建 `app/components/<your>.py`,`@register` 然後在 `__init__.py` 加一行 import。

## Layout

```
app/                  FastAPI + components + helpers
docs/                 wbs, completion, runbook
scripts/              login, deep_scan, extract_blocks, verify_rebuild
output/analysis/      blocks_per_tab.json + api catalog
output/scan/          per-tab DOM/network/screenshots
output/explore/       phase 1 探索快照
.cache/               httpx 磁碟快取
logs/render.log       per-block ok/err 結構化日誌
storage_state.json    Playwright cookies(.gitignore!)
.env                  UA_EMAIL / UA_PASSWORD / DEFAULT_STOCK_ID
```

## 注意

* 僅自用,不對外。法律 / TOS 風險見 `docs/wbs.md` R6。
* cookie 24h~7d 過期,重跑 `scripts/login.py`。
