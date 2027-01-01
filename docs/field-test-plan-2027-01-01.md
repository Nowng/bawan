# bawan 實機測試計畫 v1.0（2027-01-01 輪）

> 決策點已 resolutions（user 2027-01-01）：
> 1. **先修 launcher 加入 extras** → 本輪執行（修補後測試範圍＝278 目錄工具＋1 資源工具）
> 2. **T4 交叉驗證：要做**（驗證資料可靠度）
> 3. **報告同時存檔** → 本檔＋後續測試報告存 `docs/`

## A. 現況盤點（2027-01-01 實測）

**安裝環境**
- 安裝位置：`~/.pi/agent/git/github.com/Nowng/bawan`，HEAD = `f80db61`，版號 **1.1.0**（與工作 repo 同步）
- 啟動鏈：`pi install` → `mcp.json` → `bin/bawan-mcp` → `uv run --directory $ROOT python -m bawan.platform.app`
- 修复前安装副本 venv：`talib / pypfopt / apscheduler / vectorbt / langchain / ddddocr / onnxruntime` 全部未安裝（`bs4` 為 yfinance transitive 已存在）

**曝光面（修复前）：254 支工具，差異溯源完畢**

| 差異項 | 數量 | 內容 |
|---|---|---|
| 選裝 gate 缺席 | **25** | indicators 2（`technical_compute_indicator`、`technical_indicator_info`）、portfolio-opt 1（`portfolio_optimize`）、backtesting 15（全類）、research 3（全類）、scheduler 4（全類） |
| 長名稱被 MCP 層截斷＋雜湊改名 | 3（實際存在） | `get_company_shareholder_meeting_announceme_8fce8689`（＝`get_company_shareholder_meeting_announcements_by_code`）、`get_companies_ownership_changes_business_s_6234eafc`（＝`get_companies_ownership_changes_business_scope_trading`）、`get_company_financial_reports_supervisor_a_85c9e866`（＝`get_company_financial_reports_supervisor_acknowledgment`） |
| 資源工具 | +1 | `read_my_holdings_resource` ← MCP resource `portfolio://my-holdings`（`bawan/portfolio/tools.py:445` `_my_holdings_resource`、`:541` 註冊），pi adapter 將 resource 包成工具 |

- **成因**：launcher 用裸 `uv run`（只同步 base 依賴，未帶 extras 旗標）→ 選裝工具不註冊。修复＝launcher 加入 extras 旗標（本輪執行）。
- **時點特性**：2027-01-01 元旦休市 → 行情類工具預設日期會自然落在「最近交易日（約 2026-12-30）或空結果提示」情境，正好驗收節假日行為。

## B. 測試目標與原則

1. 以**真實 MCP 呼叫**（pi gateway → `bawan__bawan_*`）驗證每支曝光工具能抓實際資料、回報合理結構。
2. 全部 read-only、不壓測；live API 呼叫間隔 1–2 秒 sleep 尊重限速。
3. 每筆記錄：工具、輸入、狀態、耗時、warn/error **原文**、備註；中斷記錄後跳過續測。
4. 狀態分級：**PASS / WARN / FAIL / SKIP**（SKIP＝依赖未安裝 extras 的工具；launcher 修复后预期為 0 支）。

## C. 測試分層

| 層 | 內容 | 範圍 |
|---|---|---|
| **T0** 環境可達 | server 連線、工具數對帳（曝光清單 vs 型錄 278＋資源工具）、`read_my_holdings_resource` 探索 | 1 輪 |
| **T1** 分類煙霧 | 19 分類各 ≥1 支代表工具（真實數據） | ~20 呼叫 |
| **T2** 全量覆蓋 | **全部 278 支**各至少 call 一次；日期選填工具測「預設＋顯式指定」雙路徑；3 支長名稱用改名後名稱呼叫 | ~300 呼叫 |
| **T3** 邊界與錯誤 | 無效股票代號（如 `9999`）、空區間、limit 邊界、缺必填參數 → 預期「資訊性錯誤」而非 crash | ~25 抽測 |
| **T4** 數據交叉驗證 | 抽 3–5 個值對照官方來源（加權指數收盤 vs TWSE、匯率 vs 央行、景氣燈號 vs 國發會） | 3–5 點 |
| **T5** 組裝工具整合 | `post_market_briefing`（六節組裝）、`portfolio_watchlist_brief`、`technical_get_full_technical_analysis`、`read_my_holdings_resource` | 4 呼叫 |

## D. 分類 × 資料來源 × 測試方法矩陣（19 類）

| # | 分類（工具數） | 資料來源 | 測試方法要點 |
|---|---|---|---|
| 1 | 指數與市場總覽（15） | TWSE/TPEx 官方 API＋本機快取 | 指數現價/歷史非空、休市日行為、燈號分數區間 |
| 2 | 個股行情與交易（23） | TWSE/TPEx 即時＋官方 | 真實代號日/月/年線、當沖、鉅額、盤後、興櫃 |
| 3 | 風險標示與交易限制（13） | TWSE 公共服務公告 | 注意/處置/ suspensions 清單結構、公告日期格式 |
| 4 | 籌碼面與法人動向（20） | TWSE/TPEx 官方 | 外資持股比率、資融券、三大法人、董監事、借券 |
| 5 | 公司資料與治理（40） | MOPS/TWSE 公開資訊站 | 40 支全測；3 支長名稱用改名後呼叫 |
| 6 | 財務、估值與股利（15） | MOPS OpenAPI 財報 | 三大報表、EPS、股利、除權息、健康檢查、PE 分位 |
| 7 | ESG 與企業社會責任（17） | TWSE ESG 揭露評鑑 | CSR/气候/能源/水/食安各欄位結構 |
| 8 | ETF、權證與證券商（19） | TWSE/TPEx 官方 | ETF NAV/成分股、權證日交易、證券商分點/損益 |
| 9 | 期貨與選擇權（22） | 期交所官方＋Black-76 計算 | 法人部位、OI、PCR、delta；`options_greeks/payoffs/iv_surface` 數值合理性（Greeks 符號、IV>0） |
| 10 | 選股與技術分析（17） | 快取行情＋TA-Lib 計算 | 選股條件結果非空、技術指標數值域（RSI∈[0,100] 等）、確定性（同輸入同輸出） |
| 11 | 投資組合管理（31） | 本機狀態＋計算 | 加倉→檢查→降倉往返、風險儀表板、watchlist CRUD、`portfolio_optimize` |
| 12 | 回測引擎（15） | vectorbt 計算 | 策略解析→回測→報告往返、蒙地卡羅/滾動 walked-forward 結構 |
| 13 | 研究報告（3） | langchain 編排 | 綜合研究結構；外部 LLM 不可用時应 WARN 而非 FAIL |
| 14 | 總經資料（15） | macro.db（twei 合併快取：央行/主計/國發會/關務署…） | `macro_sync_status` 先行、序列非空、燈號/期限結構/信用條件 |
| 15 | 因子分析（3） | 快取行情計算 | IC/分位報酬/週轉數值合理性 |
| 16 | 排程（4） | APScheduler | add→list→run_now→remove 往返 |
| 17 | 研究迴圈（4） | 本機狀態管理 | create→list→update→record 往返 |
| 18 | 法人預估共識（1） | Yahoo Finance（live 第三方） | 2330 真實預估；網路失敗時應 WARN 而非 FAIL |
| 19 | 盤後日報編排（1） | 多類組裝 | 六節齊全、部分來源失敗不整体崩潰 |
| ＋ | `read_my_holdings_resource` | portfolio://my-holdings | 回傳持倉結構或空持倉說明 |

## E. 測試數據

- **股票**：上市 2330（台積電）、2317（鴻海）、2454（聯發科）、2881（大立光光？First金）、0050、006208；OTC 類工具執行時先查清單取樣合法代號
- **期貨/選擇權**：TX、MTX、TXO 最近到期月份
- **日期**：最近交易日（執行時動態判定；今日休市→預期 2026-12-30）、上月末、歷史日 2024-01-04、以及「今日」測休市行為
- **證券商/分點**：執行時查詢真實 codes

## F. 驗收標準

| 狀態 | 準則 |
|---|---|
| **PASS** | 結構符 schema、有效輸入非空、無未捕捉例外、耗時達標 |
| **WARN** | 有資料但帶提示（如「央行約每月更新，最近幾週可能未納入」）、空結果但有明確說明、超時但可用 |
| **FAIL** | 例外/crash、schema 不符、逾時、空結果且無說明 |
| **SKIP** | 依赖未安裝 extras（launcher 修复後预期 0 支） |

耗時預算：快取型 <3s／live API <15s／計算型 <60s。

## G. 執行紀律與分批

5 批（每批 완료後回報進度）：① 分類 1–3（51 支）→ ② 分類 4–6（75 支）→ ③ 分類 7–8（36 支）→ ④ 分類 9–10（37 支）→ ⑤ 分類 11–19＋資源工具（57＋1 支）。T3 邊界抽測穿插其間；live API 每呼叫間 sleep 1–2s。

## H. 產出

1. 實機測試報告（存 `docs/`）：分類通過率、WARN/FAIL 清單（含原文）、耗時分布、資料來源可達性表
2. FAIL/WARN 項目列入 `docs/BACKLOG.md` 待查驗
3. 逐工具 checklist 對帳表（執行時產生）

## I. 决策點 resolutions（user 2027-01-01）

1. ~~25 支門禁工具怎麼測？~~ → **先修 launcher 加入 extras**，修好後全 278 可測
2. ~~T4 交叉驗證要不要做？~~ → **要**，驗證資料可靠度
3. ~~報告落點？~~ → **同時存檔**（chat 回報＋`docs/` 存檔）
