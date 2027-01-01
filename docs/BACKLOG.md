# BACKLOG — 待查驗項目

> 2027-01-01 integration live round（`uv run pytest -m integration tests/integration`）結果：
> **2 failed, 198 passed, 22 skipped, 3982 deselected, 1 xfailed, 1 warning**（156.72s，exit 1）。
> 兩項 Failed 列為待查驗；非 code regression 的初步判讀如下，仍需後續確認。

## 1. TAIFEX `futDataDown` 403（待查驗：上游 bot 阻擋 vs 請求參數漂移）

- **失敗測試**：`tests/integration/test_taifex.py::TestFuturesDailyGateway::test_fixed_days_parse`
- **錯誤**：`POST https://www.taifex.com.tw/cht/3/futDataDown` → `403 Client Error: Forbidden`
- **呼叫鏈**：`tests/integration/test_taifex.py:153` → `bawan/sources/taifex/daily_report.py:76`（`futures_quotes`）→ `bawan/sources/taifex/download.py:31`（`download_table`）
- **伴隨 log**：`bawan/platform/circuit_breaker.py:158`「Circuit for taifex.com.tw open for 30s: HTTP 403」；`bawan/platform/api_client.py:385`「Failed to fetch bytes ... 403 Client Error: Forbidden」
- **初步判讀**：端點層 bot 阻擋（非 code regression）；README 故障排除表既有記載「期交所偶發 403，約數十分鐘冷卻」
- **待查驗**：
  - (a) 隔時重跑，確認是否為暫時性阻擋；
  - (b) 若持續 403：比對上游下載頁的請求參數／Headers 是否漂移（UA、Referer、表單欄位）；
  - (c) 評估 integration 斷言調整（retry／backoff，或標記為非阻塞）。

## 2. MOPS 法說會 `pub` 市場空資料（待查驗：資料可用性 vs 頁面結構漂移）

- **失敗測試**：`tests/integration/test_mops.py::TestInvestorConferenceGateway::test_other_markets_parse[pub]`（`tests/integration/test_mops.py:127` AssertionError）
- **現象**：MOPS 投資人會議（法說會）「pub（公開發行）」市場回傳空 rows（民國 114 年 7 月／2025-07）；測試假設該月應有資料；`otc`、`rotc` 變體通過
- **初步判讀**：資料可用性問題（該月無 pub 法說會資料，或網站已下架該筆）或頁面結構變更
- **待查驗**：
  - (a) 手動開 MOPS 法說會頁面，確認 2025-07 `pub` 是否確有資料；
  - (b) 若確定無資料 → 測試改為「允許空結果但結構正確」或改用確有資料的月份；
  - (c) 若頁面結構變更 → 更新 parser 與契約測試。

## 3. 機關名稱「關稅署」應為「關務署」（待辦：批次修正＋spec 引用 re-anchor）

- **發現脈絡**：2027-01-01 README 專案簡介改寫輪，查證總經資料來源機關名稱時發現：正式名稱為「財政部關務署」——民國 102 年（2013）元旦由「財政部關稅總局」組織改造更名（來源：web.customs.gov.tw 業務介紹／海關大事紀；data.gov.tw dataset 6053「海關進出口貿易統計」提供機關＝財政部關務署）。「財政部關稅署」並非存在機關，屬上游（twei）延誤的命名錯誤。
- **已修正（本輪）**：README.md 專案簡介段落、§4 macro 分類列（L72）、§4 資料來源表 `customs` 列（L242）——關稅署→關務署；README 引用已 re-anchor（docs-merge.md：README 1-320，digest sha256:23651ddd…）。
- **未修正（被 spec 引用，不能直接改）**：
  - `bawan/platform/registry.py:50,53`（15 支 spec 引用）
  - `bawan/macro/tools.py:311`（20 支 spec 引用）
  - `bawan/macro/parsers/customs.py:1`（2 支 spec 引用）
  - `bawan/macro/__init__.py:4`（0 支引用，可直接改）
  - `skills/bawan/SKILL.md:2277`（docs-merge 引用 6-2328）
  - `skills/bawan-macro-analysis/SKILL.md:14`（docs-merge 引用 6-219、signal-governance-constraint 引用）
- **待辦**：批次修正時需对下列檔案的 spec 引用重新錨定（重算各引用範圍 digest），再跑 `spwg verify` 確認 citations 全數通過與 drift 0。

## 4. brokerflow 2 支工具未列入 SKILL.md 型錄（待查驗：文件缺口 vs 設計排除）

- **發現脈絡**：2027-01-01 實機測試前盤點（launcher extras 修復）時發現：`bawan/brokerflow/tools.py:114` 的 `register_tools` 會註冊 `get_broker_branch_ranking` 與 `get_broker_branch_summary`（券商分點流向，依赖 brokerflow extra：ddddocr OCR＋beautifulsoup4），但 `skills/bawan/SKILL.md` 的 278 支型錄完全沒有這兩支——文件宣稱的「278 read-only tools」与程式可注册面存在落差。
- **現行處置（本輪決定）**：launcher 的 extras 清单刻意不含 brokerflow（OCR 依赖沉重；且不在型錄）→ 預設安裝曝光面＝型錄 278＋資源工具 1，与文件精确對齊。
- **待辦**：確認設計意图——(a) 若這兩支属於型錄：補進 SKILL.md 型錄＋launcher extras；(b) 若属 opt-in 領域：在 README/SKILL.md 說明 brokerflow extra 的启用方式，並考慮在缺席警告文案中指引。

## 5. fresh install 缺少 md_stocks universe 播種（待辦：查驗 Phase 1b 寫入器＋設計初始化路徑）

- **發現脈絡**：2027-01-01 實機測試（installed clone）T2／T6：`market_data_list_symbols`、`screening_run_screens` FAIL，原文 `查詢失敗: (sqlite3.OperationalError) no such table: md_stocks`；T6 複驗（約 10 分鐘後重啟 server）仍錯 → 持久性，非瞬態。
- **根因查證**：全 codebase grep 無 `CREATE TABLE`／`INSERT` md_stocks——無任何播種路徑；dev repo `bawan.db` 的 md_stocks 僅 1 列（開發殘留，非 production 資料）；installed clone `bawan.db`（163KB，12 張表：pf_portfolios/pf_positions/pf_price_alert_rules/pf_risk_alerts/pf_risk_snapshots/watchlists/watchlist_items/journal_entries/research_experiments/research_findings/scr_results/strategy_performance）無 md_stocks 表。
- **消費端**：`bawan/market_data/universe.py`（list_symbols）、`bawan/market_data/history/symbols.py:28`（md_stocks ⋈ md_price_bars 聚合）、`bawan/screening/tools.py`、`bawan/market_data/services/price_history.py`、`bawan/market_data/price_history_store.py`（find_stock_id）。
- **相關 spec**：`.superwagui/specs/requirements/bawan.taalgo.screening-universe-fix.md`（標題：TA/algo — Phase 1b：篩選 universe 修復（幽靈工具＋md_stocks 寫入器））。
- **待辦**：(a) 查驗 Phase 1b md_stocks 寫入器是否實作、觸發點為何；(b) 設計 fresh-install 初始化路徑——啟動時自動播種或獨立 seed CLI，確保 pi install 後上述兩支工具可用；(c) README 安裝說明補充此缺口。

## 6. post_market_briefing 全 section wiring 失敗且假綠（待辦：修 service 注入＋section 錯誤上浮）

- **症狀**：T5（12:25:41）與 T6 複驗（12:35:51）皆重現；`isError=False`、頂層 `status=success`，但 6 個 section 全錯：
  - `market_overview`：`'NoneType' object has no attribute 'fetch_latest_market_data'`
  - `institutional`／`credit`／`block_trades`／`news`：`'NoneType' object has no attribute 'fetch_json'`
  - `movers`：`'NoneType' object has no attribute 'fetch_data'`
- **判讀**：section builder 依賴的 service 物件為 None（注入路徑失效），持久性缺陷；且頂層 status 掩蓋 section 級失敗（假綠）。
- **待辦**：(a) 定位 briefing 工具的 service 注入鏈（_require_service／builder 構建點）；(b) section 錯誤彙總進頂層 status 或改拋 isError；(c) 測試加 payload 級健康檢查（見 §11）。

## 7. portfolio_get_historical_var／get_beta_exposure 缺 service 方法（待辦：補實作或移除註冊）

- **原文**：`查詢失敗: 'PortfolioService' object has no attribute 'get_historical_var'`；`查詢失敗: 'PortfolioService' object has no attribute 'get_beta_exposure'`。
- **判讀**：工具面註冊了這兩支，但 PortfolioService 無對應方法——註冊或實作其一缺失，實機必然 FAIL。
- **待辦**：補齊 service 方法或移除工具註冊；檢查兩支的 spec 覆蓋（若有 spec 依管線處理）。

## 8. macro_business_cycle NDC 指標名映射失效（待辦：對齊 indicator 表實際名稱）

- **症狀**：T2 呼叫 status PASS（假綠）但 `signals=[]`、`light.latest=null`，
  `errors=["indicator not found: ndc:景氣指標與燈號:景氣對策信號綜合分數", "indicator not found: ndc:景氣指標與燈號:領先指標綜合指數", "indicator not found: ndc:景氣指標與燈號:同時指標綜合指數", "indicator not found: ndc:景氣指標與燈號:落後指標綜合指數"]`。
- **對照**：同一份資料經 `get_business_cycle_indicators` 正常（2026-11＝39 紅燈，與國發會官方一致）→ 問題僅在 macro_business_cycle 的指標名映射（macro.db indicator 表 279 列，名稱可能已更新）。
- **待辦**：查 indicator 表實際 NDC 指標名、修正映射；靜默空結果應改回 isError 或至少警告。

## 9. MCP serverInfo 版號回報 fastmcp 函式庫版本（待辦：傳 bawan 版號）

- **症狀**：initialize 回應 `serverInfo={'name': 'bawan', 'version': '4.1.3'}`——4.1.3 為 fastmcp 函式庫版本（`pyproject.toml:7` pin `fastmcp==4.1.3`），非 bawan 自身版號 1.1.0（`package.json`）。
- **根因**：`bawan/platform/server.py:33` `mcp = FastMCP("bawan")` 未傳 version 參數，FastMCP fallback 報函式庫版本。
- **待辦**：`FastMCP("bawan", version=importlib.metadata.version(...))`（注意 dist 名稱與未安裝情境的 fallback）。

## 10. §1 TAIFEX 實機補強證據（2027-01-01 field 輪）

- 實機測試期間：27 支工具回報 `taifex.com.tw 暫停查詢中，約 N 秒後恢復（HTTP 4xx）` 冷卻簇＋`get_daily_futures_market_report` `403 Client Error: Forbidden for url: https://www.taifex.com.tw/cht/3/futDataDown`。
- T6 複驗（冷卻後約 10 分鐘）仍 403 → 與 §1「端點層 bot 阻擋（非 code regression）」判讀一致；bawan 斷路器／冷卻機制按設計作動（冷卻期間不送出請求、不延長封鎖）。
- **待辦**：同 §1（隔時重跑／UA 與請求參數查驗）；本節僅補強證據。

## 11. 測試 harness 改善項（tests/field/run_field_smoke.py）——✅ 全數 resolved（2027-01-01）

> **Resolved 2027-01-01**：六項全數落地於 `tests/field/run_field_smoke.py`：
> ① 30s 分段上限→完整 remaining 讀取；② classify() 加 payload 級健康檢查
> （content_issue()：errors[]/NoneType/status:error/Traceback → 假綠判 FAIL）；
> ③ list 型參數 schema 型別識別；④ pre_setup（--allow-write 建 throwaway
> watchlist）＋write 守則（WRITE_RE/GENERIC_WRITE_RE 唯讀紀律攛截）；
> ⑤ free-form 必填→NAME_PATTERNS 合成（ticker/name/expiry/query 等）；
> ⑥ probe 分類→上游失敗（403/429/timeout）改標 WARN（inconclusive）。
> 另增 CLI：--date/--date-alt（雙路徑日期）、--tools（targeted 複驗）、
> --allow-write；serverInfo 版本、server 自動推導、T3 liveness。
> 可重複執行範本：**`docs/pre-release-testing.md`**（每次 pre-release 必跑）。
> 以下為歷史記錄。

- **30s 分段讀取上限**：`:96` `_read_line(min(remaining, 30.0))` → >30s 冷呼叫誤報 FAIL（`no response within 30.0s`：backtesting_run_backtest/get_pe_river_chart/macro_sync 共 3 筆；T3 暖重試全數通過）。應以完整 remaining 讀取。
- **classify() 只看 isError**（`:247-254`）：payload 內 section 級錯誤假綠（post_market_briefing、macro_business_cycle）。應加內容層健康檢查。
- **list 型參數填 scalar**：symbols/stock_nos/records/legs/rows → 12 筆誤判 FAIL。應改 schema 型別識別。
- **有狀態工具無前置 setup**：watchlist 需先 create→add（`portfolio_watchlist_create` 存在於 `bawan/portfolio/tools.py:360`）、portfolio 需持倉、journal 需 open trade、clear 需 confirm=True（產品安全 guard 正確作動）→ ~13 筆誤判 FAIL。
- **free-form 必填參數未填** → 32 SKIP（覆蓋缺口 11.5%：'ticker' ×11、'name' ×4、'expiry'/'query'/'source' 各 ×2、'description'/'op'/'side'/'alert_id'/'condition_type'/'rule_id'/'topic' 各 ×1）。
- **probe 式分類不一致**：get_analyst_consensus 實際 429 回應於 T3 標 PASS。

## 12. 其他（待辦：低優先）

- **get_exchange_rates 系列落後約一個月**：最新資料 2026-11-30（無 12 月列）；官方央行銀行間收盤匯率 12/30＝33.050、12/31＝33.088 已可得。系列為「主要貿易對手通貨對美元匯率」（首呼 16.8s）。待辦：查來源更新頻率與同步映射（cbc 系列），判斷是來源端延遲或工具端系列選擇問題；若確為落後，回應應標明資料新鮮度。
- **資源命名不一致**：tools/list 資源 name=`_my_holdings_resource`（函式名）、uri=`portfolio://my-holdings`（`bawan/portfolio/tools.py:445`、`:541`）；SKILL.md 與 README 均未載。待辦：命名統一（如 my_holdings）＋文件補載。

## 附註（非阻塞觀察）

- `tests/integration/test_taifex.py::TestOpenApiServesJson::test_openapi_still_serves_json_for_some_endpoint` 出現 urllib3 `InsecureRequestWarning`（對本機測試 server 的未驗證 HTTPS 連線；測試本身通過）。低優先：可評估測試端關閉該 warning 或改用 http。
