# stock_analysis · uanalyze 股泰驛站 rebuild (v2)

React + TypeScript + FastAPI quant-style dashboard mirroring 31 tabs / 266 blocks from `pro.uanalyze.com.tw/lab/dashboard/tumdpro/*`. 只給自己用。

**v2 (2026-05-25)** — rewrote the Jinja2 + Plotly MVP into a React SPA with a JSON API backend. Refinitiv-style dark theme (`#0F1419` + cyan/orange). Charts: Apache ECharts (148 generic) + TradingView Lightweight Charts (K-line).

## 狀態

* v2 React + FastAPI 重構完成 @ 2026-05-25
* MVP v1 可回退:`git checkout mvp-jinja2-final`
* WBS → `docs/wbs.md`

## 快速起步

```bash
uv sync                                  # Python deps
cd apps/web && npm install               # Frontend deps

uv run python scripts/login.py           # 寫 storage_state.json (cookies)

./run.sh                                 # 同時啟動 API + Vite
```

開 http://localhost:5180/

## 架構

```
apps/
├── api/                       FastAPI v2 — pure JSON
│   └── src/api/
│       ├── main.py            CORS + router mount
│       ├── core/              config / layout / labels / logging
│       ├── clients/uanalyze   httpx + cookie + disk cache
│       ├── routers/           /api/v2/{tabs,blocks,stocks}
│       ├── services/          block_service.py (fetch + normalise)
│       └── schemas/           Pydantic models
└── web/                       React + Vite + Tailwind
    └── src/
        ├── api/               typed client + TanStack Query hooks
        ├── styles/globals.css design tokens (CSS vars)
        ├── lib/               echartsTheme / period / format / store
        ├── components/        ui/* + layout/* (Card, TabStrip, StockBar)
        └── features/
            ├── tabs/          TabPage
            └── blocks/
                ├── BlockCard.tsx      lazy-loaded card shell
                ├── BlockRenderer.tsx  type → component dispatch
                └── renderers/         one file per block type

output/analysis/blocks_per_tab.json   single source of truth (layouts)
scripts/                              login, probe, extract, verify
docs/                                 wbs, completion, runbook
storage_state.json                    Playwright cookies (.gitignore!)
```

Data flow: `blocks_per_tab.json` → `core.layout` → `routers/tabs` → React `useTab()` →
React `useBlockData()` → `routers/blocks/data` → `services.block_service.resolve_block()` → `clients.uanalyze.UanalyzeClient.get_dataset()` (httpx + cache).

## API

| Endpoint | Returns |
|---|---|
| `GET /api/v2/tabs` | `TabSummary[]` |
| `GET /api/v2/tabs/{slug}` | `TabDetail` |
| `GET /api/v2/blocks/{tab}/{idx}/data?stock_id=...` | `BlockData` |

OpenAPI: http://localhost:8000/docs

## 圖表特性 (v2)

- 滑鼠滾輪縮放、拖曳平移、雙擊 reset
- 十字準星 + tooltip
- 暗色主題（Refinitiv 風）
- 標題在 Card.Header,不重疊圖表 (修了 v1 痛點)
- K 線專用套件: TradingView Lightweight Charts
- 通用圖表: Apache ECharts (dataZoom slider + inside zoom)

## 已實作 renderer

`chart` / `kLine` / `klineThree` / `eventLabelKLine` / `dataTable` / `table` / `industryEventLabel` / `filterTable2` / `content` / `news` / `score` / `chip` / `selection` / `companyInfo` / `stockNote`

## Fallback (RawPayloadDebug)

`comboChart` (4) / `stockComparison` (1) / `radarSelection` (2) / `calculator` (1) — 顯示資料骨架,不阻擋頁面渲染。P2 補做。

## 注意

* 僅自用,不對外。
* cookie 24h~7d 過期,重跑 `scripts/login.py`。
