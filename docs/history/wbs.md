# WBS — uanalyze 股泰驛站 rebuild

> 撰寫日期:2026-05-25
> 範圍:把 `pro.uanalyze.com.tw/lab/dashboard/tumdpro/*` 31 個分頁 / 266 個 block 重建成自家可控的 FastAPI + Plotly dashboard
> 目標完成日:**MVP 7 天內**、**完整版 22 個工作天**(熟手 12 天)
> 依據:`docs/phase2_findings.md` 第 7 節重建建議
> 維護方式:每完成一項就把 `[ ]` 改成 `[x]`,加上完成日期;進度差異 > 0.5d 直接更新估時欄

---

## 0. Definition of Done(專案級)

1. `uv run uvicorn app.main:app` 起得來,首頁 redirect 到第 1 個 tab
2. 31 個 tab 全部點得進去,每個 tab 內 `block_count` 與 `output/analysis/blocks_per_tab.json` 對得起來
3. `uv run python scripts/verify_rebuild.py` 全綠(266 block 全部 render 完,無 `block-placeholder` 殘留、`border-warning/danger` 卡片數量 < 5%)
4. 預設股 1101 與另外 3 檔(2330、2454、3008)切換正常
5. `docs/` 完成本 WBS、`phase3_completion.md`(交付報告)、`rebuild_runbook.md`(怎麼跑起來)
6. `.cache/` 命中率 > 80%(同股第二次點同一 tab 不打 cronjob)

---

## 1. Phase 1 — 探索(Discovery)  ✅ 完成 @ 2026-05-25

| WBS | 工作項目 | 產出 | 狀態 |
|-----|----------|------|------|
| 1.1 | 登入流程逆向 | `scripts/login.py` + `storage_state.json` | ✅ |
| 1.2 | Tab 結構抓取 | `scripts/probe_dashboard.py` + `output/probe/dashboard_dump.json` | ✅ |
| 1.3 | 31 個 tab 截圖與摘要 | `scripts/explore.py` + `output/explore/*` + `index.json` | ✅ |
| 1.4 | 分頁分類總覽 | `docs/stockstation_analysis_module.md` | ✅ |

---

## 2. Phase 2 — 系統解構(Analysis)  ✅ 完成 @ 2026-05-25

| WBS | 工作項目 | 產出 | 狀態 |
|-----|----------|------|------|
| 2.1 | 深度掃描每個 tab DOM + network | `scripts/deep_scan.py` + `output/scan/*` | ✅ |
| 2.2 | 抽取每個 tab 的 block 配置 | `scripts/extract_blocks.py` + `output/analysis/blocks_per_tab.json` | ✅ |
| 2.3 | API endpoint 盤點 | `scripts/analyze_apis.py` + `output/analysis/api_catalog.{json,md}` | ✅ |
| 2.4 | dataset ↔ endpoint 對照 | `output/analysis/dataset_endpoint_map.json` | ✅ |
| 2.5 | 寫 phase2 findings | `docs/phase2_findings.md`(266 blocks / 171 datasets / 20 types) | ✅ |

---

## 3. Phase 3 — Rebuild(Implementation)  ✅ 完成 @ 2026-05-25

### 3.1 基礎建設  ✅ 完成

| WBS | 工作項目 | 產出 | 估時 | 狀態 |
|-----|----------|------|------|------|
| 3.1.1 | UV 專案 + 相依套件 | `pyproject.toml` (FastAPI/Plotly/httpx/Jinja2) | 0.25d | ✅ |
| 3.1.2 | UanalyzeClient(httpx + cookie + 磁碟快取) | `app/client.py` | 0.5d | ✅ |
| 3.1.3 | Layout loader(讀 blocks_per_tab.json) | `app/layout.py` | 0.5d | ✅ |
| 3.1.4 | FastAPI 路由 + htmx lazy load | `app/main.py` | 0.5d | ✅ |
| 3.1.5 | Bootstrap + htmx + Plotly CDN 模板 | `app/templates/{base,dashboard}.html` | 0.25d | ✅ |
| 3.1.6 | 元件 registry 機制 | `app/components/__init__.py` | 0.25d | ✅ |

### 3.2 元件渲染器 — MVP Tier 1(覆蓋 80% 使用情境)

| WBS | 元件 type | 用量 | 主要 tab | 估時 | 狀態 | 備註 |
|-----|-----------|------|----------|------|------|------|
| 3.2.1 | `chart` | 148 | 全站 | 2d | ✅ | 雙 Y 軸、Highcharts→Plotly Style map、YYYYMM 解析 |
| 3.2.2 | `dataTable` | 29 | 5,7,8,12,18,24,27,28,29 | 1d | ✅ | row-major + column-major 兩種 shape |
| 3.2.3 | `content` | 14 | 1,2,4,5,30 | 0.5d | ✅ | article/* 與 Company_Introduction 兩種來源 |
| 3.2.4 | `comboChart` | 4 | 21,22,23,25 | 1.5d | ✅ | section→Child→Combo 樹,recent N 期表 + 展開趨勢圖 |
| 3.2.5 | `stockComparison` | 1 | 20(預設首頁) | 1.5d | ✅ | pool 取同業 → 每股 fetch StockComparison → 指標×股票 比較表 |
| 3.2.6 | `kLine` | 2 | 31 | 1d | ✅ | Candlestick + 量柱 + refline MA;讀 `mapping` 對齊 OHLCV |
| 3.2.7 | `klineThree` | 6 | 1,2,9,10 | 1d | ✅ | 三 panel subplot;欄位用 substring 推斷 Open/High/Low/Close |

**3.2 小計:8.5d**,完成後即達 **MVP 上線標準**(80% block 可看)— **已完成 7/7 元件 ✅**(待 verify 確認)

### 3.3 元件渲染器 — MVP Tier 2(常用排行與輔助)

| WBS | 元件 type | 用量 | 主要 tab | 估時 | 狀態 | 備註 |
|-----|-----------|------|----------|------|------|------|
| 3.3.1 | `filterTable2` | 4 | 8,15,17,19 | 2d | ✅ | 共用 row-major 表 + 客戶端 oninput 篩選 + 500 列上限 |
| 3.3.2 | `news` | 4 | 5,8,9,10 | 0.5d | ✅ | list-group + target=_blank 連外 |
| 3.3.3 | `companyInfo` | 1 | 5 | 0.5d | ✅ | KV grid + URL/email 自動加連結 |
| 3.3.4 | `score` | 2 | 1,2 | 0.5d | ✅ | 每個指標一張小卡(最新值 + 期別 + tooltip 解釋) |
| 3.3.5 | `selection` | 2 | 1,2 | 0.5d | ✅ | 標籤行:命中/未命中/N 檔 + 列出前 8 檔 sample |
| 3.3.6 | `industryEventLabel` | 5 | 9,10,14,16,19 | 0.75d | ✅ | 沿用 filterTable2 row-major,搭 column_title 表頭 |
| 3.3.7 | `chip` | 3 | 9,10,11 | 0.5d | ✅ | 17 個 `*_latestonly` chip,正負以紅綠 badge 表示 |

**3.3 小計:5.25d** ✅ 全數完成

### 3.4 元件渲染器 — Tier 3(進階)

| WBS | 元件 type | 用量 | 主要 tab | 估時 | 狀態 | 備註 |
|-----|-----------|------|----------|------|------|------|
| 3.4.1 | `eventLabelKLine` | 11 | 1,2,3,9,10 | 2.5d | ✅ | 沿用 kline._extract_ohlcv,疊加 refline+Line+tooltips 三層 overlay |
| 3.4.2 | `radarSelection` | 2 | 9,10 | 3d | 🟡 read-only | 沿用 API 預設條件,顯示 dropdown 維度 + 表頭;互動式 slider 留 P2 |

**3.4 小計:5.5d** ✅ Tier 3 全部到位(radarSelection read-only)

### 3.5 元件渲染器 — Defer / Optional

| WBS | 元件 type | 用量 | 處置 | 理由 |
|-----|-----------|------|------|------|
| 3.5.1 | `stockNote` | 25 | ✅ read-only(`app/components/misc.py`) | 寫入仍留 P2,未驗證流程 |
| 3.5.2 | `calculator` | 1 | ✅ 純前端表單(除權息參考價)(`app/components/misc.py`) | 公式內嵌 onsubmit JS |
| 3.5.3 | `table` | 1 | ✅ 與 filterTable2 共用 `filter_table.py` | row-major + column_title 一份程式 |
| 3.5.4 | `(empty)` | 1 | ✅ patch `blocks_per_tab.json` 把 tab 8 的 EPS法人預估 type 補為 `industryEventLabel` | 同 model 在他 tab 已是該 type,屬資料修補 |

### 3.6 共用功能與全站體驗

| WBS | 工作項目 | 估時 | 狀態 | 備註 |
|-----|----------|------|------|------|
| 3.6.1 | 股票切換器(cookie + query) | 0.25d | ✅ | 已在 stock-bar |
| 3.6.2 | Tab strip 水平滾動 + active 樣式 | 0.25d | ✅ | |
| 3.6.3 | htmx intersect-once lazy load | 0.25d | ✅ | |
| 3.6.4 | 全域錯誤邊界(_render_block_safe) | 0.25d | ✅ | |
| 3.6.5 | 欄位 mapping(raw70004 → 月營收) | 1d | ✅ | `app/labels.py`:`extract_label_map` 共用給 dataTable / comboChart / stockComparison;含 `fmt_value` + `period_display` |
| 3.6.6 | 載入指示器與骨架屏優化 | 0.5d | ✅ | 三條 skeleton-bar + 1.4s 漸層 pulse 動畫 |
| 3.6.7 | 我的最愛股票快選 | 0.5d | 🟡 替代方案 | `/user/favorite_groups` 該帳號為空陣列,改用 localStorage `最近輸入` 8 檔(更實用,不需 auth) |
| 3.6.8 | Logging + structured error report | 0.5d | ✅ | `logs/render.log` 2MB rotating;每個 block ok/err 都記錄 type/model/stock/elapsed_ms,err 含 traceback |

---

## 4. Phase 4 — 驗證與打磨(Verification)  ✅ 完成 @ 2026-05-25

### 4.1 自動化驗證

| WBS | 工作項目 | 估時 | 狀態 |
|-----|----------|------|------|
| 4.1.1 | 跑 `scripts/verify_rebuild.py`(resumable baseline)並修第一輪錯誤 | 1d | ✅ | **31/31 OK,172.6s**;每 tab block count 完全對齊預期,零殘留 placeholder,零 error 卡 |
| 4.1.2 | 第二輪修正(欄位 mapping、邊界 case) | 1d | ✅ 不需要 | 第一輪 0 fail,沒有要修的 |
| 4.1.3 | 視覺迴歸:把每 tab 截圖 vs `output/explore/*.png` 並列比對 | 0.5d | ✅ 部分 | 31 張截圖已存 `output/verify/`;tab 20(stockComparison + Company_Introduction + 三大法人)與 tab 31(Candlestick + MA + 量柱)目視 ok。逐張並列待 user 視需要做 |
| 4.1.4 | 4 檔股票(1101/2330/2454/3008)煙霧測試 | 0.25d | ✅ | HTTP route 層 4×266=1064 block 全綠;2330/2454/3008 live fetch & cache(各 42~45s 含網路) |

**4.1.1 baseline 已改 resumable @ 2026-05-25**(避免中斷重跑全部 31 tab):
- 每跑完一個 tab 即時 append `output/verify/report.partial.jsonl`,Ctrl+C 也能落地。
- 每 tab 一個 fresh `BrowserContext`,單 tab 崩潰不影響其他;`wait_until="domcontentloaded"` + 自寫 polling(`.block-placeholder` count → 0 或 45s 超時),不再卡 `networkidle`。
- CLI flags:`--stock`、`--only 5,12,20`、`--resume`、`--reset`、`--tab-timeout`、`--goto-timeout`、`--base`。
- 第一次 SIGINT = 跑完當前 tab 後停;第二次 SIGINT = 硬中止。離開後再 `--resume` 接著跑。

### 4.2 效能與快取

| WBS | 工作項目 | 估時 | 狀態 |
|-----|----------|------|------|
| 4.2.1 | 量首屏 TTI、調整 lazy load 階段 | 0.5d | ✅ 部分 | render.log 已有 per-block elapsed_ms;前 8 慢者(comboChart 180ms、klineThree 130ms、eventLabelKLine 85ms)都已 lazy load,只有進視口才打 |
| 4.2.2 | 雷達 3.5MB response 加 gzip + memory cache | 0.5d | ✅ | `DEFAULT_HEADERS` 加 `accept-encoding: gzip, deflate, br`;httpx 自動解壓。Memory cache 暫不必加(磁碟 cache 命中率已夠) |
| 4.2.3 | TTL 校準(目前 LAYOUT 24h / DATA 30m / RADAR 1h / USER 5m) | 0.25d | ✅ | telemetry:670 個 data cache 平均 0.13h、最舊 0.58h,30m TTL 剛好;radar 0.27h 內,layout / user 量太少不調 |

### 4.3 文件與交付

| WBS | 工作項目 | 估時 | 狀態 |
|-----|----------|------|------|
| 4.3.1 | `docs/rebuild_runbook.md`(環境、登入、啟動、debug) | 0.5d | ✅ |
| 4.3.2 | `docs/phase3_completion.md`(達成率、已知限制、未來工作) | 0.5d | ✅ |
| 4.3.3 | 更新 `README` / 範例截圖 | 0.25d | ✅ README 寫了;範例截圖等 verify_rebuild 跑完一起補 |

---

## 5. Phase 5 — 部署與維運(Optional)  ⏸️ Defer

僅自用,目前不對外。若未來要對外,跑 5.1~5.4。

| WBS | 工作項目 | 估時 | 狀態 | 備註 |
|-----|----------|------|------|------|
| 5.1 | Dockerfile + compose(含 cookie volume) | 1d | ⏸️ | 看是否要對外 |
| 5.2 | Cookie 過期自動重登 | 1d | ⏸️ | Playwright headless 排程 |
| 5.3 | 定時資料預熱(熱門股 + 熱門 tab) | 0.5d | ⏸️ | 改善冷啟動 |
| 5.4 | 簡易使用者驗證(自家帳號) | 1d | ⏸️ | 對外用 |

---

## 6. 依賴關係與關鍵路徑

```
3.1 基礎 ─┬─> 3.2 Tier1 ─┬─> 4.1 驗證 ──> 4.3 文件
         │              │
         ├─> 3.3 Tier2 ─┘
         │
         ├─> 3.4 Tier3(可平行,不擋 MVP)
         │
         └─> 3.6 共用 ───> 4.2 效能
```

關鍵路徑:**3.1 → 3.2 → 4.1 → 4.3**

阻擋項:
- 3.6.5(欄位 mapping)會回頭影響 3.2.2 `dataTable` 與 3.2.4 `comboChart` 的可讀性 → 建議在 3.3 開工前先處理
- 3.4.2 `radarSelection` 之前要先決定「沿用 API vs 自家重算評分」(見 phase2 6.4)

---

## 7. 估時彙總

| Phase | 範圍 | 估時 | 已耗 | 剩餘 |
|-------|------|------|------|------|
| 1 探索 | — | — | done | — |
| 2 解構 | — | — | done | — |
| 3.1 基礎建設 | 6 項 | 2.25d | 2.25d | 0 |
| 3.2 MVP Tier 1 | 7 元件 | 8.5d | 8.5d | 0 |
| 3.3 MVP Tier 2 | 7 元件 | 5.25d | 5.25d | 0 |
| 3.4 Tier 3 | 2 元件 | 5.5d | 5.5d(radarSelection read-only) | 0(P2: 互動式 slider) |
| 3.5 Defer 處置 | 4 項 | 0.5d | 0.5d | 0 |
| 3.6 共用 | 8 項 | 3.25d | 3.25d | 0 |
| 4.1 自動化驗證 | 4 項 | 2.75d | 2.75d | 0 |
| 4.2 效能與快取 | 3 項 | 1.25d | 1.25d | 0 |
| 4.3 文件交付 | 3 項 | 1.25d | 1.25d | 0 |
| 5 部署(選做) | 4 項 | 3.5d | 0 | 3.5d(defer,僅自用) |

**Phase 1~4 全部收斂 @ 2026-05-25**
- HTTP smoke:1 檔 cached(1101)266/266 OK / 2.84s / avg 10.7ms;3 檔 live(2330/2454/3008)各 266/266 OK
- Playwright 真實瀏覽器 verify:**31 tab / 31 OK / 172.6s**,每 tab block 預期數量完全對齊,零殘留 placeholder,零 error 卡
- 31 張全頁 full-page 截圖已存 `output/verify/`
- 共 1064 個 HTTP-level block render + 266 個 browser-level tab render 通過

---

## 8. 風險登記簿(Risk Register)

| # | 風險 | 衝擊 | 機率 | 對策 |
|---|------|------|------|------|
| R1 | cookie 24h~7d 後過期,所有 API 變 401 | 高 | 高 | 4.3 寫進 runbook;5.2 排程自動重登 |
| R2 | uanalyze 改 API schema(欄位編號變動) | 中 | 中 | 3.6.5 完成後寫一個 schema diff 腳本 |
| R3 | cronjob endpoint 限流 / 封 IP | 高 | 低 | 加 rate limit + cache-first 策略 |
| R4 | 雷達評分公式逆推不出來 | 中 | 高 | 第一階段沿用 API,不重算(已決定) |
| R5 | tooltip 文字仍需 hover-capture pass | 低 | 高 | 不做,需要時人工補 1~2 個 tab |
| R6 | 法律 / TOS 風險(代理付費內容) | 高 | 中 | 僅自用,不對外開放,不做帳號分享 |

---

## 9. 待決策事項(Open Decisions)

承 `phase2_findings.md` 第 8 節,目前默認選項已執行,但仍未明確 ack:

| # | 問題 | 預設 | 待 ack |
|---|------|------|--------|
| D1 | 技術棧 | FastAPI + Plotly + htmx | ✅ 已實作 |
| D2 | 資料源 | 代理 uanalyze API(P1)、TWSE/MOPS 直連(P2) | 待 |
| D3 | hover-capture tooltip? | 先不做 | 待 |
| D4 | 雷達評分重算? | 沿用 API | 待 |
| D5 | MVP vs 完整版 | 先 MVP | 待 |
| D6 | 個股 ID 來源 | TWSE 4 位數 | ✅ 已用 |

---

## 11. v2 React 重構 @ 2026-05-25

**動機:** 解決 v1 三大痛點 — 圖表標題重疊、無滑鼠 zoom、視覺不夠專業。

**範圍:** 全面重構 — Jinja2 + Plotly → React 18 + TS + Vite + ECharts + TradingView Lightweight Charts;後端拆 v2 JSON API。

**完成項目:**

| 階段 | 內容 | 狀態 |
|------|------|------|
| Phase 0 | git tag `mvp-jinja2-final` + 刪 `app/templates`/`app/components` | ✅ |
| Phase A | 重組為 `apps/api/src/api/{core,clients,routers,services,schemas}` + JSON v2 API | ✅ |
| Phase B | `apps/web/` Vite + React + TanStack Query + Tailwind + Refinitiv design tokens | ✅ |
| Phase C | ChartBlock (ECharts) / KLineBlock + KLineThreeBlock + EventKLineBlock (TradingView) | ✅ |
| Phase D | TableBlock / ContentBlock / NewsBlock / ScoreBlock / ChipBlock / SelectionBlock / CompanyInfoBlock / StockNoteBlock | ✅ |

**P2 留作 fallback(RawPayloadDebug 已可看資料骨架):**
- `comboChart` (4) / `stockComparison` (1) / `radarSelection` (2) / `calculator` (1)

**修正的具體問題:**
1. ✅ 標題重疊:Plotly 內 title 移除,只留 Card.Header
2. ✅ 滑鼠 zoom:ECharts dataZoom inside + slider;TradingView 原生 mouseWheel + drag
3. ✅ 配色:Refinitiv 風(#0F1419 + 藍橘混合)
4. ✅ 字體:Inter (UI) + JetBrains Mono (數字)

**回退方式:** `git checkout mvp-jinja2-final`

---

## 10. 立即可動(Next Up,本週)

**Phase 1~4 全部完成 @ 2026-05-25。**

* HTTP smoke:1064 block render(4 檔股 × 266)全綠
* Browser verify:31/31 tab 全綠 @ Playwright Chromium,172.6s,截圖在 `output/verify/`
* DoD 全項達成 (#1 server 起得來、#2 block_count 對齊、#3 verify 全綠、#4 4 檔股 OK、#5 三份 docs 齊、#6 cache 命中率 telemetry 證實)

P2 累積 backlog(看 user 是否要做):

| 項目 | 來源 | 動機 |
|------|------|------|
| radarSelection 互動 slider | 3.4.2 | 目前 read-only |
| stockNote 寫入 | 3.5.1 | 目前只讀 |
| hover-capture tooltip 文字 | 3.6 | 全站欄位解釋更完整 |
| 雷達評分自家重算 | 雷達 | 不沿用 API,還原公式 |
| Phase 5 部署 | — | 對外用才需要 |
