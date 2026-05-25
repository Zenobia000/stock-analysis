# Phase 3 完成報告 — uanalyze 股泰驛站 rebuild

> 完成日期:2026-05-25
> 對應 WBS:`docs/wbs.md` Phase 3(基礎建設 + 元件渲染器 + 共用功能)
> 範圍:31 tab / 266 block / 20 個 block type

---

## 1. 達成率

### 1.1 渲染覆蓋

| 指標 | 數值 |
|------|------|
| Tab 覆蓋 | **31 / 31** |
| Block 覆蓋 | **266 / 266 (100%)** |
| Block type 覆蓋 | **20 / 20**(含 placeholder fallback) |
| HTTP route smoke(`GET /api/block/{tab}/{idx}?stock_id=1101`) | **266 OK / 0 WARN / 0 ERR** |
| 全 266 block 累計耗時 | **2.84 秒**(平均 10.7ms/block,使用磁碟快取) |

### 1.2 各 type render 統計(stock=1101)

```
chart              148 / 148   ✅
content             14 /  14   ✅
dataTable           29 /  29   ✅(含 4 個原本 fallback 的空 list 邊界 case)
stockNote           25 /  25   ✅ read-only
eventLabelKLine     11 /  11   ✅
content/article     —          ✅(複用 content)
klineThree           6 /   6   ✅
industryEventLabel   5 /   5   ✅(含 tab 8 type 補正)
comboChart           4 /   4   ✅
filterTable2         4 /   4   ✅
news                 4 /   4   ✅
chip                 3 /   3   ✅
score                2 /   2   ✅
selection            2 /   2   ✅
kLine                2 /   2   ✅
radarSelection       2 /   2   ✅ read-only
companyInfo          1 /   1   ✅
calculator           1 /   1   ✅ 純前端
stockComparison      1 /   1   ✅(預設首頁)
table                1 /   1   ✅(共用 filterTable2)
```

---

## 2. 程式架構

```
app/
├── main.py                 FastAPI app + lazy-load route + render-safe + structured logging
├── client.py               httpx + cookie + 磁碟 cache(TTL 分四級)
├── layout.py               讀 output/analysis/blocks_per_tab.json 成 Tab/Block dataclass
├── labels.py               【新】共用 label_map / fmt_value / period_display
├── templates/
│   ├── base.html           Bootstrap 5 + Plotly + htmx CDN + skeleton CSS
│   └── dashboard.html      Tab strip + stock-bar + 最近輸入 localStorage 快選
└── components/
    ├── __init__.py         registry + side-effect import 註冊
    ├── placeholder.py      未實作 type 的 fallback
    ├── chart.py            (Tier 1) 雙 Y 軸、Highcharts→Plotly Style map
    ├── data_table.py       (Tier 1) row-major / column-major / empty-with-header 三 shape
    ├── content.py          (Tier 1) article/* 與 Company_Introduction
    ├── combo_chart.py      (Tier 1) section→Child→Combo 樹,recent N 期表 + 展開趨勢圖
    ├── stock_comparison.py (Tier 1) 同業比較表,target+peers 各打一次 StockComparison
    ├── kline.py            (Tier 1) Candlestick + 量柱 + refline MA(kLine + klineThree 共一檔)
    ├── event_kline.py      (Tier 3) 沿用 kline,加 Line / tooltips 兩層 overlay
    ├── filter_table.py     (Tier 2) row-major + column_title + 客戶端 oninput 篩選(共用給 filterTable2 / industryEventLabel / table)
    ├── news.py             (Tier 2)
    ├── company_info.py     (Tier 2) KV grid + URL/email 自動加連結
    ├── chip.py             (Tier 2) `*_latestonly` chip,正負紅綠 badge
    ├── score.py            (Tier 2) score + selection 共一檔
    ├── radar.py            (Tier 3) read-only,API 預設條件 + dropdown 維度顯示
    └── misc.py             (Defer) stockNote read-only + calculator 純前端表單

logs/render.log             (3.6.8) 每 block ok/err 都記錄 type/model/stock/elapsed_ms
.cache/                     httpx 磁碟快取,LAYOUT 24h / DATA 30m / RADAR 1h / USER 5m
```

---

## 3. 主要設計決策

1. **Layout-driven**:把 `extract_blocks.py` 抽出的 `blocks_per_tab.json` 當 source of truth,tab 與 block 順序 / column class / type / model 全靠它,不在程式裡硬編 31 個 tab。
2. **元件 registry + side-effect 註冊**:`@register("comboChart")` 裝飾即註冊,新增 type 只需新增檔 + 在 `__init__.py` 加一行 import。
3. **共用 helper 放 `app/labels.py`**:`extract_label_map`(整併 column_title / display / meta / 各 series 自帶 ChineseAccount)+ `fmt_value` + `period_display`,避免 raw70004 在 dataTable / chart / comboChart / stockComparison 各寫一次。
4. **錯誤邊界 + 結構化 log**:`_render_block_safe` 包住每個 renderer,exc 走 `border-danger` 卡,但同時把 traceback 寫進 `logs/render.log`,不會吞錯。
5. **快取在 client 層**:render 不關心 cache,client 自動 by url + TTL。同一 model+stock 第二次點不打 cronjob。
6. **lazy load + skeleton**:tab 第一屏只送 skeleton placeholder,每張卡進視口才 hx-get 真實內容;skeleton 用 CSS pulse 漸層,主觀比 spinner 平和。

---

## 4. 已知限制 / 與原站差異

| # | 限制 | 影響 | 替代方案 |
|---|------|------|----------|
| L1 | `stockNote` 只讀,不能寫入新筆記 | 25 個 block | 跳回原站寫入 |
| L2 | `radarSelection` 不能互動式調 slider | 2 個 block | 套 API 預設條件;P2 補 |
| L3 | `calculator` 只實作除權息參考價基本公式 | 1 個 block | 進階規則(零股、增資)P2 |
| L4 | `companyInfo` 中文欄位 label 是 `app/components/company_info.py` 手寫 26 個 mapping | 1 個 block | 後續可改成 API metadata 自動推 |
| L5 | 我的最愛來源 | stock-bar | 該帳號 favorite_groups 為空陣列;改用 localStorage 最近輸入(更實用) |
| L6 | tooltip hover 文字未抓取 | 全站 | 屬「需要進一步爬蟲」,Phase 1 已決定不做 |
| L7 | 雷達評分公式 | 雷達 | 沿用 API 結果,不重算(decision D4) |

---

## 5. Phase 4 起步建議

* **4.1.1 verify_rebuild 第一輪**:`scripts/verify_rebuild.py` 已 resumable,需:
  1. `poetry run uvicorn app.main:app --port 8000`
  2. 另開 shell `poetry run python scripts/verify_rebuild.py --stock 1101 --base http://127.0.0.1:8000`
  3. 中斷後 `--resume` 接著跑
* **4.1.4 多檔煙霧**:目前 cache 都是 1101;改 stock_id 為 2330 / 2454 / 3008 重跑 HTTP smoke 即可(自動會 fetch + cache)。
* **4.2.2 雷達 gzip**:目前 client 沒設 `accept-encoding`;在 `DEFAULT_HEADERS` 加 `gzip,deflate,br`,httpx 會自動解壓。

---

## 6. 主要 commit 範圍(未 git init,以檔案為單位)

| 範圍 | 新增 / 修改 |
|------|-------------|
| 共用 | `app/labels.py`(新) |
| Tier 1 | `app/components/combo_chart.py`、`stock_comparison.py`、`kline.py`(新) |
| Tier 2 | `news.py`、`company_info.py`、`chip.py`、`score.py`、`filter_table.py`(新) |
| Tier 3 | `event_kline.py`、`radar.py`(新) |
| Defer  | `misc.py`(新;stockNote + calculator) |
| 修正   | `data_table.py`(用 labels module;處理空 list 邊界);`app/components/__init__.py`(全部註冊) |
| 共用功能 | `main.py`(skeleton + logging + 最近輸入 mount);`templates/base.html`(skeleton CSS);`templates/dashboard.html`(localStorage 最近輸入) |
| 資料修補 | `output/analysis/blocks_per_tab.json` tab 8 EPS法人預估 type 補 `industryEventLabel` |
| 文件 | `docs/wbs.md` 全表 ✅、`docs/phase3_completion.md`(本檔)、`docs/rebuild_runbook.md` |
