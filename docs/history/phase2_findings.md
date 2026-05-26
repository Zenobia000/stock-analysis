# Phase 2 — 系統架構與 Block 邏輯歸納

> 探索日期:2026-05-25
> 涵蓋:31 tabs · 266 blocks · 171 distinct datasets · 134 API endpoints
> 目的:在動手重建前,先把系統結構、資料源、組件型態、未知處全部攤開

---

## 1. 系統架構

整體分三層,職責分明:

```
┌─────────────────────────┐
│  瀏覽器 (React SPA)      │  pro.uanalyze.com.tw/lab/dashboard/tumdpro/{moduleId}
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  api.uanalyze.com.tw     │  認證 / 布局 / 使用者設定 / 追蹤
│                          │
│  /user/laboratories/...  │  → 回傳「這個 tab 有哪些 block」(products[])
│  /user/lab_setting/...   │  → 雷達 slider 設定、stock_note 內容
│  /user/tracking          │  → analytics POST(每頁都打)
│  /data/fetch/article/X   │  → 富文本內容(教學說明)
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  cronjob.uanalyze.com.tw │  實際數值資料(96 個 dataset endpoint)
│                          │
│  /data_fetch/api/        │  → 個股或市場資料
│    <DatasetName>/        │
│    [<StockID>]           │  例:MonthlyRevenue_sorting_table/1101
│  /data_fetch/api_user/   │  → 使用者帶入的雷達評分
└─────────────────────────┘
```

**關鍵設計** —— 整個 dashboard 是 **layout-driven**:
- 點 tab → 抓 `affiliates/<id>` 拿 layout(products[] 陣列)
- 每個 product 是 `{name, model, type, column, options}` —— 等同一個 React 元件 spec
- 前端依 `type` 決定要 render 哪個元件,依 `model` 決定要打哪個 cronjob endpoint
- 同樣的元件 + 不同的 dataset 可以重複使用,所以新增分頁不用改前端 code

這個架構也就是說:**我們重建時不用一個 block 寫一個 page,只要寫好 ~15 個元件,再用一份 layout JSON 驅動即可**。

---

## 2. 認證流程

1. POST 表單到 `https://pro.uanalyze.com.tw/login-page`,送 `email` / `password`
2. Set-Cookie 寫入 session(`storage_state.json` 保存後可重複使用)
3. 所有 api/cronjob 請求帶 cookie

**重點**:`cronjob.uanalyze.com.tw` 也需要登入 cookie。沒登入會回 401 / redirect。

---

## 3. 資料源拓樸

### Host: `api.uanalyze.com.tw`(配置/狀態)

| Endpoint | 用途 | 範例 |
|----------|------|------|
| `/user/laboratories/tumdpro/affiliates/:id` | tab 的 block layout | 21 個 tab 使用 |
| `/user/lab_setting/radar/<name>` | 雷達 slider 設定值 | A0015, RadarSelection_Ted |
| `/user/lab_setting/radar/stock_note` | 個股筆記內容 | 多個 tab |
| `/user/tracking` | analytics | 31 個 tab(每頁打) |
| `/user/favorite_groups` | 我的最愛 | 1 個 tab |
| `/data/fetch/article/:id` | 富文本說明(教學、課程) | 4 個 article |

### Host: `cronjob.uanalyze.com.tw`(資料)

96 個 endpoint,全部 GET,URL pattern:
```
https://cronjob.uanalyze.com.tw/data_fetch/api/<DatasetName>[/<StockID>]
https://cronjob.uanalyze.com.tw/data_fetch/api_user/<DatasetName>/<UserID>[/<StockID>]
```

**資料大小重點 endpoint**(>100KB):

| Dataset | 大小 | 用途 |
|---------|------|------|
| `RadarSelection_Ted` / `_Ted_1` | 3.5 MB | 雷達:全市場排行+評分(預先 join) |
| `LatestFinancialResultRankings` | 638 KB | 已公布財報個股 |
| `PublishedMonthlyRevenueSingleRankings` | 640 KB | 月營收公布快報 |
| `OrderVisibilitySingleRankings` | 589 KB | 訂單能見度排行 |
| `TWSD_TUMD` / `OTCIndex_TUMD` / `IndividualStock_TUMD` / `TWSE_Futures_TUMD` | 360~430 KB | TUMD 訊號時間序列 |
| `IPOSchedule` | 211 KB | IPO 抽籤表 |
| `KLine_MA` / `KLine_Index` | ~230 KB | K 線 + 均線 |
| `QFIIHoldingsVSStockPrice` | 193 KB | 外資持股 vs 股價 |
| `News/:id` | 109 KB | 新聞 |
| `FinancialRatio` | 125 KB | 財務比率大全 |
| `TreasuryStockEvent` | 90 KB | 庫藏股事件 |
| `StatementOfFinancialPosition` | 93 KB | 資產負債表 |
| `IncomeStatement` | 71 KB | 損益表 |

---

## 4. Block 統計

| 指標 | 數量 |
|------|------|
| 分頁 | 31 |
| Block 總數 | **266** |
| Distinct dataset model | **171** |
| Distinct component type | **20** |

### 4.1 組件型態分佈(這是我們要重建的元件清單)

| Component Type | Count | 首次載入抓資料 | 說明 |
|----------------|-------|----------------|------|
| `chart` | 148 | 59 | 通用圖表(主力,占 56%) |
| `dataTable` | 29 | 15 | 一般資料表 |
| `stockNote` | 25 | 0 | 使用者筆記(每 tab 都有一個) |
| `content` | 14 | 1 | 富文本(article 或 Company_Introduction) |
| `eventLabelKLine` | 11 | 4 | 帶事件標籤的 K 線(TUMD 視覺化) |
| `klineThree` | 6 | 1 | 組合型 K 線(日/週/月) |
| `industryEventLabel` | 5 | 0 | 產業事件標籤(法人預估) |
| `news` | 4 | 1 | 新聞列表 |
| `filterTable2` | 4 | 3 | 可篩選大表(排行類) |
| `comboChart` | 4 | 4 | 三表(損益/資產/現金流)的圖+表組合 |
| `chip` | 3 | 1 | 標籤式法人動向 |
| `score` | 2 | 2 | 評分卡(雷達分數) |
| `selection` | 2 | 2 | 選股結果列表 |
| `radarSelection` | 2 | 2 | 雷達選股器(含 slider) |
| `kLine` | 2 | 2 | K 線圖(主力) |
| `stockComparison` | 1 | 1 | 同業比較表(主軸) |
| `companyInfo` | 1 | 0 | 公司資訊卡 |
| `calculator` | 1 | 0 | 除權息計算機(無 API) |
| `table` | 1 | 0 | 簡易 table |
| `(empty)` | 1 | 0 | `Consensus_EPS_Estimatetable_R0001`(type 為空) |

**重要洞察**:`chart` 一種型態就占了一半以上,先把它寫好就能解決大半 block。

### 4.2 最常重複的 Dataset(優先實作)

| Model | Reuse Count | 備註 |
|-------|-------------|------|
| `stock_note` | 25 | 使用者筆記(寫入需 auth) |
| `Company_Introduction` | 6 | 公司簡介 |
| `Consensus_EPS_Estimatetable_R0001` | 6 | EPS 法人預估表 |
| `TWSD_TUMD` | 5 | 加權指數 TUMD |
| `MonthlyRevenueVSStockPrice` | 5 | 月營收 vs 股價 |
| `EPSRevenueConsensusEstimate` | 5 | 年營收&EPS 共識 |
| `InstitutionalInvestorsNet` | 5 | 三大法人買賣超日報 |
| `KLine_Daily_Weekly_Monthly` | 4 | 組合 K 線 |
| `IndividualStock_TUMD` | 4 | 個股 TUMD |
| `News` | 4 | 新聞 |
| `StockPriceVSEPS` | 4 | 股價 vs EPS |
| `ShortTermRevenueVSLongTermRevenue` | 4 | 長短期營收 |

---

## 5. 每個 Tab 的 Block 列表

完整內容見 `output/analysis/blocks_per_tab.md`(自動產生)。重點摘要:

| # | Tab | Blocks | 首次 Call | 主要組件 |
|---|------|--------|-----------|----------|
| 01 | 臥射預備(多) | 11 | 5 | score, klineThree, eventLabelKLine, selection |
| 02 | 摸摸頭(空) | 11 | 2 | score, klineThree, eventLabelKLine, selection |
| 03 | 指數TUMD | 3 | 2 | eventLabelKLine×3 |
| 04 | 戰情監控 | 2 | 1 | chart + content |
| 05 | 公司簡介 | 14 | 6 | chart×4 + dataTable×4 + 其他 |
| 06 | 台股基本面 | 21 | 5 | chart×20(最大量) |
| 07 | 崩盤漲跌統計 | 11 | 3 | dataTable×6 + chart×3 |
| 08 | 法人預估動態 | 7 | 4 | chart×3 + news + table |
| 09 | 臥射預備-多方雷達 | 8 | 2 | **radarSelection** + 多個輔助圖 |
| 10 | 摸摸頭-空方雷達 | 8 | 1 | **radarSelection_Ted_1** + 輔助 |
| 11 | 籌碼面 | 14 | 3 | chart×9 + dataTable×3 |
| 12 | 月營收 | 10 | 5 | dataTable + chart×8 |
| 13 | ❤️淡旺季分析 | 16 | 3 | chart×15(全是季節性圖) |
| 14 | ⭐追蹤成長數據 | 12 | 4 | chart×11 |
| 15 | 訂單能見度 | 11 | 5 | **filterTable2** + chart×8 |
| 16 | 股票評價 | 14 | 6 | chart×12(本益比河流圖等) |
| 17 | 財報搶先看 | 14 | 1 | **filterTable2** + chart×10 |
| 18 | 庫藏股 | 4 | 3 | dataTable×2 + chart |
| 19 | ⭐營收公布快報 | 12 | 1 | **filterTable2** + chart×8 |
| 20 | ❤️同業比較 | 4 | 1 | **stockComparison** + 輔助 |
| 21 | 損益表 | 13 | 5 | **comboChart** + chart×11 |
| 22 | 資產負債表 | 6 | 5 | **comboChart** + chart×4 |
| 23 | 現金流量表 | 4 | 3 | **comboChart** + chart×2 |
| 24 | 股息政策 | 11 | 6 | dataTable + chart×8 + calculator |
| 25 | 財務比率 | 2 | 1 | **comboChart**(財務比率大全) |
| 26 | ⭐業外分析 | 10 | 6 | chart×9 |
| 27 | 董監持股 | 3 | 2 | dataTable×2 |
| 28 | 子公司/轉投資 | 4 | 3 | dataTable×3 |
| 29 | 公開申購資訊 | 2 | 1 | dataTable(IPO) |
| 30 | 實體及線上課 | 1 | 0 | content |
| 31 | ⭐股價K線圖 | 3 | 2 | **kLine**×2 |

**Tab 的設計慣例**:大多數 tab 結尾都有一個 `stock_note` block(個股研究筆記)。

---

## 6. 已知的「坑」(rebuild 時要小心)

### 6.1 欄位命名不直覺
`cronjob` API 回傳的欄位名都是 `raw70004`、`raw70007`、`raw70008` 這種代號,**不是** `revenue`、`yoy` 這種人類可讀的名字。對應表沒有出現在 API 回傳裡,推測是寫死在前端 React component 的 props mapping。

舉例(`MonthlyRevenue_sorting_table/1101`):
```
row_title_center: 202604     ← 年月
raw70004: 12213195           ← 月營收(千元)?
raw70007: -1.6               ← 月增率(%)?
raw70008: -3.69              ← 年增率(%)?
raw70009: 45472613           ← 累計營收(千元)?
raw70011: -4.57              ← 累計年增率(%)?
raw70012: ""                 ← 公司備註
```
**[TODO 確認邏輯]** 每個 dataset 的欄位 mapping 都要逐一驗證。建議從 DOM 抓表頭文字反推。

### 6.2 Tooltip / 分析 hint 是 portal 渲染
DOM 裡的 `<div class="ua-tooltip-trigger">` 是空的,內容在 hover 時才注入 portal。`faq` 欄位在 layout config 裡全部是 null。要拿到「該怎麼看這個圖」的提示,需要:
- (a) 用 Playwright 一個個 hover → 抓 portal,慢但完整
- (b) 看 React component source(被 minify,難讀)
- (c) 從畫面截圖讓人看(實際用得到的可能有限)

**[TODO]** 決定要不要做 hover-capture pass。

### 6.3 Lazy loading
首次載入只抓「viewport 內第一個 block」的資料,其他要捲到 viewport 才打 API。我的掃描已 scroll-to-bottom,但有些 chart 是 hover 時才抓細節(例如 tooltip 的點位資料)。
**[TODO]** 確認:rebuild 是要全載 vs 仿原本 lazy?

### 6.4 雷達巨無霸 response
`RadarSelection_Ted` 一個 endpoint 回 3.5MB,內含全市場個股 × 多項指標的預計算分數矩陣。
- 好處:前端不用算分,直接 render
- 壞處:更新頻率不明(cron 推測每日)、頻寬大、需要 cache 策略
**[TODO 確認邏輯]** 評分公式不確定,要寫成「沿用 API」還是「自己重算」是大決策。

### 6.5 `_user` endpoints 帶 user ID
`/data_fetch/api_user/A0015Score/35707/1101` —— `35707` 是使用者 ID。重建時這部份是「個人化結果」,如果沒有自家評分公式,只能繼續呼叫 uanalyze 的 API。

### 6.6 部分 block 沒有 `single_type`
`Consensus_EPS_Estimatetable_R0001` 在 tab 8 是 empty,在 tab 9/10/14/16/19 是 `industryEventLabel`。同一個 model 在不同 tab render 方式不同,設計時要支援「同 dataset 多 view」。

### 6.7 `tabId` 缺失
Tab 1(臥射預備多)的入口是 `tumdpro/tumdpro` 而不是數字 id;Tab 20(同業比較)是 `27004`。**[TODO]** 確認 `tumdpro/tumdpro` 是不是「使用者預設 / 個人化」入口。

---

## 7. 重建建議

### 7.1 Tech Stack(待你決定)

| 選項 | 優點 | 缺點 |
|------|------|------|
| **Plotly Dash** | Python 全棧、callback 機制好做 dashboard | 動態 layout 複雜時 callback 會炸 |
| **Streamlit** | 開發最快、寫 script 就能跑 | 互動深度有限,re-run 模式不適合 250+ block |
| **FastAPI + React/Vue** | 完全自由,可仿原 UX | 前後端兩塊都要寫,工程量最大 |
| **FastAPI + 純 HTML/htmx** | 簡單、Server-rendered、可 progressively 加 chart | 圖表還是要 JS lib(Plotly/ECharts) |

**Linus 看法**:既然 dashboard 已經是 layout-driven,**重建也該 layout-driven**——一份 JSON 描述「哪個 tab 有哪些 block」,程式只關心「給定 type 跟 dataset,render 出來」。這套架構在四種 stack 都能做,但 **Dash 或 FastAPI+htmx 最契合**。

### 7.2 建議的開發順序(由內到外、由簡到難)

| Step | 內容 | 預估工時 |
|------|------|----------|
| 0 | 抽 cookie / 寫 `UanalyzeClient` httpx wrapper | 0.5d |
| 1 | 把 `affiliates/:id` 跟 `data_fetch/api/...` 兩種 endpoint 包成 `get_layout()`、`get_dataset(name, stock_id)` | 0.5d |
| 2 | 建立 layout JSON loader(讀我們已 dump 的 31 個 tab config) | 0.5d |
| 3 | **第一個 PoC**:`chart` 元件 + `MonthlyRevenueVSStockPrice` dataset → 一張圖 | 1d |
| 4 | 把 chart 元件做通用化(plotly express + 自動 X/Y axis 偵測) | 2d |
| 5 | dataTable 元件 + `MonthlyRevenue_sorting_table`(順便驗證欄位 mapping) | 1d |
| 6 | comboChart(損益/資產/現金流) | 2d |
| 7 | filterTable2(訂單能見度、財報搶先看) | 2d |
| 8 | stockComparison(同業比較主軸) | 2d |
| 9 | radarSelection + slider 互動 + 重算/沿用 API | 3d |
| 10 | eventLabelKLine + kLine(TUMD 視覺化、最複雜) | 4d |
| 11 | content / news / stockNote / chip / score / 其他長尾 | 2d |
| 12 | tab 切換、stock 選擇、global state | 2d |

**總計約 22 個工作天**(全職),熟手可壓到 10~12 天。

### 7.3 範圍取捨建議

**核心 MVP(5~7 天可達)** —— 涵蓋 80% 使用情境:
- Tab 12(月營收)、16(股票評價)、20(同業比較)、21~23(三表)、24(股息政策)
- 元件:chart, dataTable, comboChart, stockComparison
- 一個 stock selector + tab 切換
- 不做雷達、TUMD、filterTable2(這些是「進階使用」)

**完整版** —— 含雷達、TUMD、所有 ranking 表,如上 22 天估計。

---

## 8. 待你決定的事

| # | 問題 | 我的建議 |
|---|------|----------|
| 1 | 技術棧 | FastAPI + Plotly(後端 Python、前端輕量),或 Plotly Dash |
| 2 | 資料源 | 第一階段直接代理 uanalyze API(需保持登入),第二階段視需要改用公開資料(TWSE/MOPS/Yahoo) |
| 3 | 是否要做 hover-capture 抓 tooltip 文字? | 先不做。需要時再做 1~2 個 tab |
| 4 | 是否實作雷達評分公式? | 第一階段沿用 API,有空再逆推 |
| 5 | MVP vs 完整版 | 先 MVP,跑得起來再加 |
| 6 | 個股 ID 來源 | 用 TWSE 4 位數即可(API 已驗證) |

回我這幾題,我就開動 Phase 3。
