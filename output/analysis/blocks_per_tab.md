# Block Inventory per Tab

**31** tabs · **266** total blocks · **171** distinct dataset models

## 01. 臥射預備(多)  (pathname=`tumdpro`, id=31797)

Blocks: **11** · Cronjob calls: **7**
Unmatched datasets (called but not in config): `WebStockInfo, StockPool`

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | [多方]技術指標全掃描評分表 | `A0015Score` | score | md-8 | ✓ | 4,731 | - |
| 2 | [個股]組合型K棒 | `KLine_Daily_Weekly_Monthly` | klineThree | md-4 | ✓ | 2,941 | - |
| 3 | 股泰TUMD視覺化(所有指標免費版本皆己提供) | `IndividualStock_TUMD` | eventLabelKLine | md-8 | ✓ | 361,541 | - |
| 4 | [多]技術指標掃描(不代表漲跌機率，請勿直接買/賣高分股) | `A0015Rankings` | selection | md-4 | ✓ | 53,819 | - |
| 5 | 股泰加權指數視覺化(所有指標免費版本皆已提供) | `TWSD_TUMD` | eventLabelKLine | md-8 | ✓ | 426,456 | - |
| 6 | 個股分析筆記(小版) | `stock_note` | stockNote | md-4 | — | - | - |
| 7 | 股泰驛站：使用教學專區 | `article/201` | content | md-8 | — | - | - |
| 8 | [加權指數]組合型K棒 | `TWSE_KLine_Daily_Weekly_Monthly` | klineThree | md-4 | — | - | - |
| 9 | 優分析產業趨勢追蹤 | `article/221` | content | md-8 | — | - | - |
| 10 | 5年席勒本益比(經週期調整本益比) | `IndividualStockShillerCAPE5Y` | chart | md-4 | — | - | - |
| 11 | 股泰驛站使用教學影片 | `article/222` | content | md-8 | — | - | - |

## 02. 摸摸頭(空)  (pathname=``, id=31922)

Blocks: **11** · Cronjob calls: **2**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | [空方]技術指標全掃描評分表 | `A0015_1Score` | score | md-8 | ✓ | 4,755 | - |
| 1 | [個股]組合型K棒 | `KLine_Daily_Weekly_Monthly` | klineThree | md-4 | — | - | - |
| 2 | 股泰TUMD視覺化(所有指標免費版本皆己提供) | `IndividualStock_TUMD` | eventLabelKLine | md-8 | — | - | - |
| 3 | [空]技術指標掃描(不代表漲跌機率，請勿直接買/賣高分股) | `A0015_1Rankings` | selection | md-4 | ✓ | 108,994 | - |
| 4 | 股泰加權指數視覺化(所有指標免費版本皆已提供) | `TWSD_TUMD` | eventLabelKLine | md-8 | — | - | - |
| 5 | 個股分析筆記(小版) | `stock_note` | stockNote | md-4 | — | - | - |
| 6 | 股泰驛站：使用教學專區 | `article/201` | content | md-8 | — | - | - |
| 7 | [加權指數]組合型K棒 | `TWSE_KLine_Daily_Weekly_Monthly` | klineThree | md-4 | — | - | - |
| 8 | 優分析產業趨勢追蹤 | `article/221` | content | md-8 | — | - | - |
| 9 | 5年席勒本益比(經週期調整本益比) | `IndividualStockShillerCAPE5Y` | chart | md-4 | — | - | - |
| 10 | 優分析產業趨勢追蹤(舊文) | `article/196` | content | md-8 | — | - | - |

## 03. 指數TUMD  (pathname=``, id=32596)

Blocks: **3** · Cronjob calls: **2**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 加權指數視覺化(所有指標免費版本皆已提供) | `TWSD_TUMD` | eventLabelKLine | md-6 | — | - | - |
| 1 | 櫃買指數TUMD視覺化(所有指標免費版本皆已提供) | `OTCIndex_TUMD` | eventLabelKLine | md-6 | ✓ | 363,904 | - |
| 2 | TX台灣指數期貨TUMD視覺化(所有指標免費版本皆已提供) | `TWSE_Futures_TUMD` | eventLabelKLine | md-6 | ✓ | 368,633 | - |

## 04. 戰情監控  (pathname=``, id=32938)

Blocks: **2** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | [股泰研發]市場戰情監控（快訊模式） | `MarketStatistics_Ted` | chart | md-8 | ✓ | 4,469 | - |
| 1 | 股泰統計數據分享 | `article/224` | content | md-8 | — | - | - |

## 05. 公司簡介  (pathname=``, id=24800)

Blocks: **14** · Cronjob calls: **6**
Unmatched datasets (called but not in config): `companyProductMix`

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 各項產品營收金額 | `ProductMix` | chart | md-6 | ✓ | 1,053 | - |
| 1 | 營收比重 | `companyProduct` | chart | md-6 | ✓ | 2,316 | - |
| 2 | 歷年外部客戶區域營收(客戶營運總部所在地) | `HistoricalRegionalRevenueTrend` | chart | md-6 | ✓ | 993 | - |
| 3 | 銷售區域 | `CompanyArea` | chart | md-6 | ✓ | 859 | - |
| 4 | 公司簡介 | `Company_Introduction` | content | md-6 | — | - | - |
| 5 | 年報/前十大股東關係表 | `MOPSAnnualReportAndConCall` | dataTable | col-sm-6 | ✓ | 5,603 | - |
| 6 | 法說會歷史紀錄 | `RoadShowHistoricalFiles` | dataTable | md-6 | — | - | - |
| 7 | 每季財務報告書 | `FinancialReportFileLink` | dataTable | md-6 | — | - | - |
| 8 | (個股)重要數據公布行事曆 | `OperatingResultReleaseSchedule` | dataTable | md-6 | — | - | - |
| 9 | 公司基本資料 | `CompanyInfo` | companyInfo | md-6 | — | - | - |
| 10 | 個股新聞/公告 | `News` | news | md-6 | — | - | - |
| 11 | 列入合併財報子公司 | `InvesteeConsolidated` | dataTable | md-12 | — | - | - |
| 12 | 即將召開法說會公司 | `UpComingConferenceCallSingleRankings` | dataTable | md-12 | — | - | - |
| 13 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 06. 台股基本面  (pathname=`_twfundamental`, id=33779)

Blocks: **21** · Cronjob calls: **5**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 加權指數-席勒本益比 | `TWSEIndexShillerCAPE` | chart | md-12 | ✓ | 10,130 | - |
| 2 | 加權指數VS上市公司淨利率 | `TWSEvsAggregateNetProfitMargin` | chart | md-6 | ✓ | 3,117 | - |
| 3 | 加權指數VS上市公司淨利率(去除台積電) | `TWSEvsAggregateNetProfitMarginExTSMC` | chart | md-6 | ✓ | 3,157 | - |
| 4 | 指數上市公司長短期平均營收 | `TWSEAggregateAverageRevenue` | chart | md-6 | ✓ | 12,999 | - |
| 5 | 指數上市公司存貨銷售比 | `TWSEAggregateInventories` | chart | md-6 | ✓ | 8,535 | - |
| 6 | 指數上市公司合計資本支出 | `TWSEAggregateCapex` | chart | md-6 | — | - | - |
| 7 | 指數上市公司合計資本支出(去除台積電) | `TWSEAggregateCapexExTSMC` | chart | md-6 | — | - | - |
| 8 | 加權指數大盤本益比(證交所版本) | `TWSEPERVSIndex` | chart | md-6 | — | - | - |
| 9 | 加權指數大盤淨值比(證交所版本) | `TWSEPBRVSIndex` | chart | md-6 | — | - | - |
| 10 | 加權指數大盤殖利率(證交所版本) | `TWSEYieldVSIndex` | chart | md-6 | — | - | - |
| 11 | 加權指數成分股(排除金融)合計營收 | `TWSEAggregateRevenue` | chart | md-6 | — | - | - |
| 12 | 加權指數成分股(排除金融)合計毛利 | `TWSEAggregateGrossMargin` | chart | md-6 | — | - | - |
| 13 | 加權指數成分股(排除金融)合計營業利益 | `TWSEAggregateOperatingMargin` | chart | md-6 | — | - | - |
| 14 | 加權指數成分股(排除金融)合計淨利 | `TWSEAggregateNetProfitMargin` | chart | md-6 | — | - | - |
| 15 | 加權指數-本益比(排除金融) | `TWSEAggregatePER` | chart | md-6 | — | - | - |
| 16 | 加權指數-淨值比(排除金融) | `TWSEAggregatePBR` | chart | md-6 | — | - | - |
| 17 | 加權指數-市值營收比(排除金融) | `TWSEAggregatePSR` | chart | md-6 | — | - | - |
| 18 | [市值熱圖]台股指數細產業表現 | `SubIndustry_Index_Heatmap` | chart | col-xs-12 col-sm-12 | — | - | - |
| 19 | [月營收熱圖]台股指數細產業表現 | `SubIndustry_Revenue_Heatmap` | chart | md-12 | — | - | - |
| 20 | 台灣上市公司—營業收入預估（新台幣） | `TWSERevenueForecast` | chart | md-6 | — | - | - |
| 21 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 07. 崩盤漲跌統計  (pathname=``, id=33767)

Blocks: **11** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 歷年指數崩盤前後「平均報酬率」 | `TWSECrashStatistics` | dataTable | md-12 | ✓ | 1,170 | - |
| 1 | 2008崩盤個股還原報酬率統計 | `TWSEFY2008CrashStatistics` | dataTable | md-12 | ✓ | 599 | - |
| 2 | 2011崩盤個股還原報酬率統計 | `TWSEFY2011CrashStatistics` | dataTable | md-12 | ✓ | 594 | - |
| 3 | 2015崩盤個股還原報酬率統計 | `TWSEFY2015CrashStatistics` | dataTable | md-12 | — | - | - |
| 4 | 2018年「關稅戰」崩盤事件：個股還原報酬率統計 | `TWSEFY2018CrashStatistics` | dataTable | md-12 | — | - | - |
| 5 | 台股過去4次崩盤漲跌統計(皆還原報酬率) | `E0001_2_1SingleRankings` | dataTable | md-12 | — | - | - |
| 6 | 公司簡介 | `Company_Introduction` | content | md-6 | — | - | - |
| 7 | 每股盈餘VS股價 | `StockPriceVSEPS` | chart | md-6 | — | - | - |
| 8 | 毛利率 | `gross_margin` | chart | md-6 | — | - | - |
| 9 | 月營收VS股價 | `MonthlyRevenueVSStockPrice` | chart | md-6 | — | - | - |
| 10 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 08. 法人預估動態  (pathname=``, id=34153)

Blocks: **7** · Cronjob calls: **4**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | [年]營收&EPS預測共識統計(過去vs法人預估). | `EPSRevenueConsensusEstimate` | chart | md-6 | ✓ | 3,234 | - |
| 1 | [年]毛利率&營業利益率預測共識統計(過去vs法人預估). | `MarginConsensusEstimate` | chart | md-6 | ✓ | 2,022 | - |
| 2 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` |  | md-6 | — | - | - |
| 3 | 分析師評等趨勢圖(小) | `AnalystRatingChangeTrend` | chart | md-4 | ✓ | 6,574 | - |
| 4 | 個股/產業新聞/公告 | `News` | news | md-8 | ✓ | 108,639 | - |
| 5 | 法人買賣超概況 | `InstitutionalInvestorsNet` | dataTable | md-4 | — | - | - |
| 6 | 月營收超乎法人預期清單 | `RevenueMonthlyYTDExceedingAnalystExpectationsSingleRankings` | filterTable2 | md-12 | — | - | - |

## 09. 臥射預備-多方雷達  (pathname=``, id=32356)

Blocks: **8** · Cronjob calls: **2**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 法人動向追蹤 | `FundFlow_InstitutionalInvestors` | chip | md-6 | ✓ | 1,262 | - |
| 1 | 組合K棒 | `KLine_Daily_Weekly_Monthly` | klineThree | md-6 | — | - | - |
| 2 | 【股泰驛站】多方動能選股雷達 | `RadarSelection_Ted` | radarSelection | md-12 | ✓ | 3,508,557 | - |
| 3 | 股泰視覺化圖表(過去統計，勿視為投資建議) | `IndividualStock_TUMD` | eventLabelKLine | md-6 | — | - | - |
| 4 | 加權指數視覺化(所有指標免費版本皆已提供) | `TWSD_TUMD` | eventLabelKLine | md-6 | — | - | - |
| 5 | [年]營收&EPS預測共識統計(過去vs法人預估). | `EPSRevenueConsensusEstimate` | chart | md-6 | — | - | - |
| 6 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` | industryEventLabel | md-6 | — | - | - |
| 7 | 個股新聞/公告 | `News` | news | md-6 | — | - | - |

## 10. 摸摸頭-空方雷達  (pathname=``, id=32435)

Blocks: **8** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 法人動向追蹤 | `FundFlow_InstitutionalInvestors` | chip | md-6 | — | - | - |
| 1 | 組合K棒 | `KLine_Daily_Weekly_Monthly` | klineThree | md-6 | — | - | - |
| 2 | 【摸摸頭】空方選股雷達 | `RadarSelection_Ted_1` | radarSelection | md-12 | ✓ | 3,530,178 | - |
| 3 | 股泰視覺化圖表(過去統計，勿視為投資建議) | `IndividualStock_TUMD` | eventLabelKLine | md-6 | — | - | - |
| 4 | 加權指數視覺化(所有指標免費版本皆已提供) | `TWSD_TUMD` | eventLabelKLine | md-6 | — | - | - |
| 5 | [年]營收&EPS預測共識統計(過去vs法人預估). | `EPSRevenueConsensusEstimate` | chart | md-6 | — | - | - |
| 6 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` | industryEventLabel | md-6 | — | - | - |
| 7 | 個股新聞/公告 | `News` | news | md-6 | — | - | - |

## 11. 籌碼面  (pathname=`stockbasicinfo-fundflow`, id=23369)

Blocks: **14** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 法人動向 | `FundFlow_InstitutionalInvestors` | chip | md-12 | — | - | - |
| 1 | 三大法人買賣超日報表 | `InstitutionalInvestorsNet` | dataTable | md-6 | — | - | - |
| 2 | 外資持股比率 | `QFIIHoldingsVSStockPrice` | chart | md-6 | ✓ | 192,840 | - |
| 3 | 董監持股比率 | `BoardHoldingsVSStockPrice` | chart | md-6 | ✓ | 4,827 | - |
| 4 | 股價VS股東人數 | `NumberOfShareholders` | chart | md-6 | ✓ | 6,140 | - |
| 5 | 股價VS借券賣出餘額 | `SecuritiesBorrowingBalance` | chart | md-6 | — | - | - |
| 6 | 券資比 | `ShortInterestAsOfMarginPurchase` | chart | md-6 | — | - | - |
| 7 | 融資增減 | `MarginPurchaseIncrease` | chart | md-6 | — | - | - |
| 8 | 融資餘額VS融資使用率 | `MarginBalanceVSMarginUtilization` | chart | md-6 | — | - | - |
| 9 | 融券增減 | `ShortInterestIncrease` | chart | md-6 | — | - | - |
| 10 | 融券餘額VS融券使用率 | `ShortInterestVSShortSellUtilization` | chart | md-6 | — | - | - |
| 11 | 股權分散表 | `ShareHoldersStatistics` | dataTable | md-12 | — | - | - |
| 12 | 大戶持股變化表 | `MajorInvestorsHoldings` | table | md-6 | — | - | - |
| 13 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 12. 月營收  (pathname=`monthly-revenue`, id=23368)

Blocks: **10** · Cronjob calls: **5**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 月營收變化表 | `MonthlyRevenue_sorting_table` | dataTable | md-12 | ✓ | 38,542 | - |
| 2 | 月營收VS股價 | `MonthlyRevenueVSStockPrice` | chart | md-6 | ✓ | 10,335 | - |
| 3 | 月營收VS年增率(YoY) | `MonthlyRevenueAndYoY` | chart | md-6 | ✓ | 11,144 | - |
| 4 | 長短期營收 | `ShortTermRevenueVSLongTermRevenue` | chart | md-6 | ✓ | 11,472 | - |
| 5 | 歷年單月營收 | `MonthlyRevenueEveryYear` | chart | md-6 | ✓ | 1,850 | - |
| 6 | 股價營收比VS營收 | `PSRvsRevenueTTM` | chart | md-6 | — | - | - |
| 7 | 長短期累計營收成長率VS股價 | `CumulativeRevenueGrowthVSPrice` | chart | md-6 | — | - | - |
| 8 | 月營收成長率 | `MonthlyRevenueGrowthRate` | chart | md-6 | — | - | - |
| 9 | 營業利益VS營業利益率 | `OPMargin_Ratio` | chart | md-6 | — | - | - |
| 10 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 13. ❤️淡旺季分析  (pathname=``, id=27920)

Blocks: **16** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 歷年單月營收 | `MonthlyRevenueEveryYear` | chart | md-6 | — | - | - |
| 1 | 月營收VS股價 | `MonthlyRevenueVSStockPrice` | chart | md-6 | — | - | - |
| 2 | 累計月營收追蹤(實際營收vs法人vs我的預估)-新版 | `MonthlyRevenueTrackingConcensuslModule` | chart | md-6 | ✓ | 2,708 | - |
| 3 | 月營收VS年增率(YoY) | `MonthlyRevenueAndYoY` | chart | md-6 | — | - | - |
| 4 | 月營收淡旺季 | `SeasonalRevenue` | chart | md-6 | ✓ | 1,403 | - |
| 5 | 季營收淡旺季 | `SeasonalQuarterlyRevenue` | chart | md-6 | ✓ | 1,251 | - |
| 6 | 歷年單季本業獲利(營業利益) | `OperatingProfitEveryQuarter` | chart | md-6 | — | - | - |
| 7 | 本業獲利淡旺季 | `SeasonalOperatingProfit` | chart | md-6 | — | - | - |
| 8 | 歷年單季稅後淨利 | `QuarterlyProfitEveryYear` | chart | md-6 | — | - | - |
| 9 | 稅後淨利淡旺季 | `SeasonalProfit` | chart | md-6 | — | - | - |
| 10 | 毛利率淡旺季 | `SeasonalGrossProfitMargin` | chart | md-6 | — | - | - |
| 11 | 營益率淡旺季 | `SeasonalOPM` | chart | md-6 | — | - | - |
| 12 | 單月自結【稅前損益】 | `MonthlyPretaxProfitUnauditedEveryYear` | chart | md-6 | — | - | - |
| 13 | 單季自結【營業利益】 | `QuarterlyUnaduitedOPMEveryYear` | chart | md-6 | — | - | - |
| 14 | 單季自結【稅前淨利】 | `QuarterlyUnaduitedPATEveryYear` | chart | md-6 | — | - | - |
| 15 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 14. ⭐追蹤成長數據  (pathname=``, id=34907)

Blocks: **12** · Cronjob calls: **4**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 累計月營收追蹤(實際營收vs法人vs我的預估)-新版 | `MonthlyRevenueTrackingConcensuslModule` | chart | md-6 | — | - | - |
| 1 | 月營收VS年增率(YoY) | `MonthlyRevenueAndYoY` | chart | md-6 | — | - | - |
| 2 | 季EPS表現追蹤(實際VS法人共識) | `EPSTrackingActualVSForecastModule` | chart | md-6 | ✓ | 1,993 | - |
| 3 | 季營收表現追蹤(實際VS法人共識) | `RevenueTrackingActualVSForecastModule` | chart | md-6 | ✓ | 2,064 | - |
| 4 | 季毛利率表現追蹤(實際VS法人共識) | `GMTrackingActualVSForecastModule` | chart | md-6 | ✓ | 2,028 | - |
| 5 | 季營業利益率表現追蹤(實際VS法人共識) | `OPMTrackingActualVSForecastModule` | chart | md-6 | ✓ | 2,091 | - |
| 6 | 季營業毛利表現追蹤(實際VS法人共識) | `GrossProfitTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 7 | 季營業利益表現追蹤(實際VS法人共識) | `OperatingProfitTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 8 | 長短期營收合計年增率VS股價 | `MR24MTotalYOYVSDailyCloseM` | chart | md-6 | — | - | - |
| 9 | 長短期營業利益合計年增率VS股價 | `OP8QTotalYOYVSDailyCloseP` | chart | md-6 | — | - | - |
| 10 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` | industryEventLabel | md-6 | — | - | - |
| 11 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 15. 訂單能見度.  (pathname=``, id=35440)

Blocks: **11** · Cronjob calls: **5**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 訂單能見度篩選真好用 | `OrderVisibilitySingleRankings` | filterTable2 | md-12 | ✓ | 588,709 | - |
| 1 | 存貨銷售比(月)(每季更新一次). | `InventoryToRecentSales` | chart | md-6 | ✓ | 18,338 | - |
| 2 | 存貨細項(原始科目). | `InventoriesDatailOriginal` | chart | md-6 | ✓ | 2,526 | - |
| 3 | 合約負債VS佔營收比重VS季營收 | `CurrentContractLiabilitiesVSRevenue` | chart | md-6 | ✓ | 4,727 | - |
| 4 | 投資於未來的支出項目. | `InvestForFuture` | chart | md-6 | ✓ | 8,589 | - |
| 5 | 月營收VS股價 | `MonthlyRevenueVSStockPrice` | chart | md-6 | — | - | - |
| 6 | 長短期營收 | `ShortTermRevenueVSLongTermRevenue` | chart | md-6 | — | - | - |
| 7 | [年]營收&EPS預測共識統計(過去vs法人預估). | `EPSRevenueConsensusEstimate` | chart | md-6 | — | - | - |
| 8 | [年]毛利率&營業利益率預測共識統計(過去vs法人預估). | `MarginConsensusEstimate` | chart | md-6 | — | - | - |
| 9 | 公司簡介 | `Company_Introduction` | content | md-6 | — | - | - |
| 10 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 16. 股票評價  (pathname=`stock-valuation`, id=23372)

Blocks: **14** · Cronjob calls: **6**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 本益比走勢圖 | `HistoricalPer` | chart | md-6 | ✓ | 7,624 | - |
| 2 | 股價淨值比走勢圖 | `HistoricalPbr` | chart | md-6 | ✓ | 7,632 | - |
| 3 | 本益比河流圖(PE Band) | `PE_Band` | chart | md-6 | ✓ | 8,091 | - |
| 4 | 淨值比河流圖 | `PB_Band` | chart | md-6 | ✓ | 8,196 | - |
| 5 | 10年席勒本益比(經週期調整後本益比) | `IndividualStockShillerCAPE` | chart | md-6 | ✓ | 8,311 | - |
| 6 | 5年席勒本益比(經週期調整後本益比) | `IndividualStockShillerCAPE5Y` | chart | md-6 | ✓ | 9,191 | - |
| 7 | 與大盤比較：席勒本益比PE10（景氣循環調整後本益比） | `TWSEIndexShillerCAPEVSIndividualStocks` | chart | md-6 | — | - | - |
| 8 | 股價VS本益比 | `StockPriceVSPER` | chart | md-6 | — | - | - |
| 9 | 每股淨值VS股價 | `BookValueVSPrice` | chart | md-6 | — | - | - |
| 10 | 股價VS股價淨值比 | `StockPriceVSPBR` | chart | md-6 | — | - | - |
| 11 | 每股盈餘VS股價 | `StockPriceVSEPS` | chart | md-6 | — | - | - |
| 12 | 股價營收比VS營收 | `PSRvsRevenueTTM` | chart | md-6 | — | - | - |
| 13 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` | industryEventLabel | md-6 | — | - | - |
| 14 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 17. 財報搶先看.  (pathname=``, id=23778)

Blocks: **14** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 已公布財報個股 | `LatestFinancialResultRankings` | filterTable2 | md-12 | ✓ | 637,683 | - |
| 1 | 季EPS表現追蹤(實際VS法人共識) | `EPSTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 2 | 季營收表現追蹤(實際VS法人共識) | `RevenueTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 3 | 季毛利率表現追蹤(實際VS法人共識) | `GMTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 4 | 季營業利益率表現追蹤(實際VS法人共識) | `OPMTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 5 | 季營業毛利表現追蹤(實際VS法人共識) | `GrossProfitTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 6 | 季營業利益表現追蹤(實際VS法人共識) | `OperatingProfitTrackingActualVSForecastModule` | chart | md-6 | — | - | - |
| 7 | [年]營收&EPS預測共識統計(過去vs法人預估). | `EPSRevenueConsensusEstimate` | chart | md-6 | — | - | - |
| 8 | [季]營收&EPS預測共識統計(過去vs法人預估). | `QEPSRevenueConsensusEstimateRoute` | chart | md-6 | — | - | - |
| 9 | [年]毛利率&營業利益率預測共識統計(過去vs法人預估). | `MarginConsensusEstimate` | chart | md-6 | — | - | - |
| 10 | 長短期營收 | `ShortTermRevenueVSLongTermRevenue` | chart | md-6 | — | - | - |
| 11 | 三大法人買賣超日報表 | `InstitutionalInvestorsNet` | dataTable | md-6 | — | - | - |
| 12 | 公司簡介 | `Company_Introduction` | content | md-6 | — | - | - |
| 13 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 18. 庫藏股  (pathname=``, id=32974)

Blocks: **4** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 正在執行庫藏股公司 | `TreasuryStockOnGoingSingleRankings` | dataTable | md-12 | ✓ | 7,980 | - |
| 1 | 庫藏股事件圖 | `TreasuryStockEvent` | chart | md-12 | ✓ | 90,192 | - |
| 2 | [個股]庫藏股紀錄 | `TreasuryStockRecords` | dataTable | md-12 | ✓ | 2,924 | - |
| 3 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 19. ⭐營收公布快報  (pathname=``, id=25557)

Blocks: **12** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 前(上一個)月營收已公布清單 | `PublishedMonthlyRevenueSingleRankings` | filterTable2 | md-12 | ✓ | 639,877 | - |
| 1 | 累計月營收追蹤(實際營收vs法人vs我的預估)-新版 | `MonthlyRevenueTrackingConcensuslModule` | chart | md-6 | — | - | - |
| 2 | 歷年單月營收 | `MonthlyRevenueEveryYear` | chart | md-6 | — | - | - |
| 3 | 月營收VS股價 | `MonthlyRevenueVSStockPrice` | chart | md-6 | — | - | - |
| 4 | 長短期營收 | `ShortTermRevenueVSLongTermRevenue` | chart | md-6 | — | - | - |
| 5 | 公司簡介 | `Company_Introduction` | content | md-6 | — | - | - |
| 6 | EPS法人預估 | `Consensus_EPS_Estimatetable_R0001` | industryEventLabel | md-6 | — | - | - |
| 7 | 每股盈餘VS股價 | `StockPriceVSEPS` | chart | md-6 | — | - | - |
| 8 | 毛利率走勢 | `gross_margin` | chart | md-6 | — | - | - |
| 9 | 本業收入比 | `OperatingIncomeAsOfPretaxIncome` | chart | md-6 | — | - | - |
| 10 | 三大法人買賣超日報表 | `InstitutionalInvestorsNet` | dataTable | md-6 | — | - | - |
| 11 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 20. ❤️同業比較  (pathname=``, id=27004)

Blocks: **4** · Cronjob calls: **8**
Unmatched datasets (called but not in config): `WebStockInfo, StockPool, StockComparison, ReutersSmartEstimate_Revenue_Comparison, ReutersSmartEstimate_EPS_Comparison`

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 同業競爭力比較 | `StockComparisonStockPool` | stockComparison | md-12 | ✓ | 10,984 | - |
| 1 | 公司簡介 | `Company_Introduction` | content | md-6 | ✓ | 8,508 | - |
| 2 | 三大法人買賣超日報表 | `InstitutionalInvestorsNet` | dataTable | md-6 | ✓ | 34,594 | - |
| 3 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 21. 損益表  (pathname=`None`, id=23376)

Blocks: **13** · Cronjob calls: **5**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 損益表 | `IncomeStatement` | comboChart | md-12 | ✓ | 70,909 | - |
| 2 | 每股本業EBITDA與本業EBITDA利潤率 | `CoreEBITDAVSMargin` | chart | md-6 | ✓ | 3,518 | - |
| 3 | 每股EBITDA與EBITDA利潤率 | `EBITDAVSMargin` | chart | md-6 | ✓ | 3,433 | - |
| 4 | 每股盈餘VS每股本業盈餘VS本業收入比 | `EPSVSNopatPerShare` | chart | md-6 | ✓ | 5,230 | - |
| 5 | 每股盈餘VS股價 | `StockPriceVSEPS` | chart | md-6 | ✓ | 3,608 | - |
| 6 | 本業獲利VS業外損益VS匯兌損益 | `OPMVSNonOP` | chart | md-6 | — | - | - |
| 7 | 財務三率(每季趨勢) | `MajorProfitMargins` | chart | md-6 | — | - | - |
| 8 | 營業利益VS財務成本 | `OPVSInterestExpense` | chart | md-6 | — | - | - |
| 9 | 單季自結【營業利益】 | `QuarterlyUnaduitedOPMEveryYear` | chart | md-6 | — | - | - |
| 10 | 單季自結【稅前淨利】 | `QuarterlyUnaduitedPATEveryYear` | chart | md-6 | — | - | - |
| 11 | 單月自結【營業利益】 | `MonthlyOperatingProfitUnauditedEveryYear` | chart | md-6 | — | - | - |
| 12 | 單月自結【稅前損益】 | `MonthlyPretaxProfitUnauditedEveryYear` | chart | md-6 | — | - | - |
| 13 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 22. 資產負債表  (pathname=`stockbasicinfo-statementoffinancialposition`, id=23375)

Blocks: **6** · Cronjob calls: **5**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 資產負債表 | `StatementOfFinancialPosition` | comboChart | md-12 | ✓ | 92,506 | - |
| 2 | [資產負債]趨勢圖表 | `BalanceSheetTrend` | chart | md-6 | ✓ | 6,439 | - |
| 3 | [股東權益]結構 | `TotalEquityBreakdown` | chart | md-6 | ✓ | 8,781 | - |
| 4 | 現金VS債務負擔 | `CashVsDebtBurden` | chart | md-6 | ✓ | 3,870 | - |
| 5 | 負債比VS長短期金融債務比 | `DebtRatioVSDebtBurdenRatio` | chart | md-6 | ✓ | 3,480 | - |
| 6 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 23. 現金流量表  (pathname=`stockbasicinfo-statementofcashflow`, id=23374)

Blocks: **4** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 現金流量表 | `CashFlows` | comboChart | md-12 | ✓ | 35,522 | - |
| 2 | 折舊VS毛利 | `DAasofGM` | chart | md-6 | ✓ | 6,829 | - |
| 3 | 現金流量表趨勢 | `CashFlowTrend` | chart | md-6 | ✓ | 8,519 | - |
| 4 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 24. 股息政策  (pathname=`stockbasicinfo-dividendpolicy`, id=23382)

Blocks: **11** · Cronjob calls: **6**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 歷年公告股息 | `HistoricalDividendRecord` | dataTable | md-6 | ✓ | 1,858 | - |
| 1 | 現金股息政策(年配息) | `CashDividendPayoutRatio` | chart | md-6 | ✓ | 2,299 | - |
| 2 | 現金股息(季配息) | `CashDividend_info` | chart | md-6 | ✓ | 728 | - |
| 3 | 股價VS殖利率 | `StockPriceVSYield` | chart | md-6 | ✓ | 1,152 | - |
| 4 | 現金股息VS殖利率 | `CashDVDYield_byYear` | chart | md-6 | ✓ | 2,083 | - |
| 5 | 填權息天數 | `DaysOfExDVDReturn` | chart | md-6 | ✓ | 1,057 | - |
| 6 | 除權息參考價計算機 | `None` | calculator | col-xs-6 col-sm-6 col-md-6 | — | - | - |
| 7 | 每股盈餘VS現金股息 | `EPSVSCashDVD` | chart | md-6 | — | - | - |
| 8 | 除權息事件圖 | `DVDExrightEvent` | chart | md-12 | — | - | - |
| 9 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |
| 10 | 最近公布股息個股 | `DividendDeclaredSingleRankings` | dataTable | md-12 | — | - | - |

## 25. 財務比率  (pathname=`None`, id=27403)

Blocks: **2** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 財務比率大全 | `FinancialRatio` | comboChart | md-12 | ✓ | 124,622 | - |
| 2 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 26. ⭐業外分析  (pathname=`None`, id=44064)

Blocks: **10** · Cronjob calls: **6**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 本業獲利VS業外損益VS匯兌損益. | `OPMVSNonOP` | chart | md-6 | ✓ | 4,710 | - |
| 1 | 業外損益-利息收入細項 | `InterestRevenueMix` | chart | md-6 | ✓ | 3,813 | - |
| 2 | 業外損益-其他收入細項 | `OtherIncomeMix` | chart | md-6 | ✓ | 5,442 | - |
| 3 | 業外損益-其他利益及損失細項 | `OtherGainsAndLossesMix` | chart | md-6 | ✓ | 9,636 | - |
| 4 | 業外損益-財務成本細項 | `FinancialCostMix` | chart | md-6 | ✓ | 2,698 | - |
| 5 | 業外損益-權益法關聯企業損益 | `EquityMethodProfitLoss` | chart | md-6 | ✓ | 2,673 | - |
| 6 | 業外損益-除列按攤銷後成本衡量金融資產淨損益 | `NonOP_DeOfFAMeasuredAtAmortisedCost` | chart | md-6 | — | - | - |
| 7 | 本業稅後淨利率(NOPAT) | `NopatAndNopatMargin` | chart | md-6 | — | - | - |
| 8 | 每股盈餘VS每股本業盈餘VS本業收入比 | `EPSVSNopatPerShare` | chart | md-6 | — | - | - |
| 9 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 27. 董監持股  (pathname=``, id=26279)

Blocks: **3** · Cronjob calls: **2**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 董監及內部人持股明細 | `StockholdingOfDirectorsDetail` | dataTable | md-12 | ✓ | 11,057 | - |
| 1 | 持股轉讓申報表 | `StockTransfer` | dataTable | md-12 | ✓ | 47,841 | - |
| 2 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 28. 子公司/轉投資  (pathname=`None`, id=33751)

Blocks: **4** · Cronjob calls: **3**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | 列入合併財報子公司 | `InvesteeConsolidated` | dataTable | md-12 | ✓ | 56,216 | - |
| 2 | 重要子公司 | `ImportantSubsidiaries` | dataTable | md-12 | ✓ | 1,775 | - |
| 3 | 赴中國投資資訊 | `InvestmentsInChinaDetail` | dataTable | md-12 | ✓ | 31,306 | - |
| 4 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 29. 公開申購資訊  (pathname=`iposchedule`, id=23694)

Blocks: **2** · Cronjob calls: **1**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 新股抽籤日程表 | `IPOSchedule` | dataTable | md-12 | ✓ | 211,025 | - |
| 1 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |

## 30. 實體及線上課  (pathname=``, id=38105)

Blocks: **1** · Cronjob calls: **0**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 0 | 股泰課程說明 | `article/228` | content | md-6 | — | - | - |

## 31. ⭐股價K線圖  (pathname=`None`, id=24005)

Blocks: **3** · Cronjob calls: **2**

| Sort | Block Name | Model (dataset) | Type | Column | Called | Size | FAQ |
|------|------------|-----------------|------|--------|--------|------|-----|
| 1 | K線圖+各價格區間成交量分佈 | `KLine_MA` | kLine | md-12 | ✓ | 200,161 | - |
| 2 | 加權指數K線圖 | `KLine_Index` | kLine | md-12 | ✓ | 233,904 | - |
| 3 | 個股研究筆記 | `stock_note` | stockNote | md-6 | — | - | - |
