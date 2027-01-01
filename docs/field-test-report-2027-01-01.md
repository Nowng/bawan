# bawan 實機測試報告 — 2027-01-01（installed clone）

> 測試目的：驗證 `pi install git:github.com/Nowng/bawan` installed clone 之實際運作，
> 並對資料可靠度做官方來源交叉驗證（T4）。
> 環境：`~/.pi/agent/git/github.com/Nowng/bawan`（HEAD `e5c3981`，含 `8c4350f` launcher extras 修復），
> 啟動器 `bin/bawan-mcp`，venv 由 uv 首跑自建。
> 工具：`tests/field/run_field_smoke.py`（T0/T2/T3/T5，12:23–12:32）＋ `tests/field/reverify_t6.py`（T6 複验，12:35）。
> 原始記錄：`/tmp/field_test_20270101/results.jsonl`（353 筆探查＋1 筆 SUMMARY 行）、`run.log`、`summary.json`。

---

## 1. 總覽

| 項目 | 結果 |
|---|---|
| 曝光工具面 | **278 = 型錄 278**，missing=0，extra=0 ✓ |
| 資源 | 1 個：name=`_my_holdings_resource`，uri=`portfolio://my-holdings` |
| 探查記錄 | 353 筆：**PASS 254（72%）／FAIL 60（17%）／SKIP 32（9%）／WARN 7（2%）** |
| 分層 | T0：PASS 2；T2：PASS 235／WARN 2／FAIL 59／SKIP 31；T3：PASS 15／WARN 5／FAIL 0；T5：PASS 2／FAIL 1／SKIP 1 |

**FAIL 60 根因分類**：

| 類 | 數 | 性質 |
|---|---|---|
| A. TAIFEX 上游 403／冷卻 | 28 | 外因（bot 阻擋，持續性） |
| B. Yahoo 429 限流 | 1 | 外因 |
| C. harness 30s 分段讀取上限誤報 | 3 | 測試端 |
| D. harness 狀態／參數填充問題 | 24 | 測試端 |
| E. 真正產品缺陷 | 4 | md_stocks ×2、`get_historical_var`、`get_beta_exposure` |

另有 **3 個假綠**（isError=False 但內容損壞，harness 判 PASS）：`post_market_briefing`（全 section 錯誤）、`macro_business_cycle`（靜默空結果）、serverInfo 版號（見 §10）。

---

## 2. T0 環境與啟動

- 冷啟動 initialize **9.0s**（venv 已建）；T6 暖啟動 **2.4s**。
- **serverInfo=`{'name': 'bawan', 'version': '4.1.3'}`** ← 缺陷：回報 fastmcp 函式庫版本
  （`pyproject.toml:7` pin `fastmcp==4.1.3`），而非 bawan 自身版號 1.1.0（`package.json`）。
  根因：`bawan/platform/server.py:33` `mcp = FastMCP("bawan")` 未傳 version 參數。→ BACKLOG §8。
- 長名稱截斷＋hash 改名 3 支（已知問題，見測試計畫 §工具面盘点）：
  `get_company_shareholder_meeting_announceme_8fce8689`、`get_companies_ownership_changes_business_s_6234eafc`、
  `get_company_financial_reports_supervisor_a_85c9e866`。
- 啟動背景副作用：macro 同步於啟動時執行——installed clone 长出 `macro.db` **581MB**
  （indicator 279 列、obs **3,412,987** 列、sync_log 7）；`meta` 顯示
  `sync.last_ok.{cbc,securities,ndc,bot,customs}` = 2027-01-01 04:26–04:32 UTC（測試期間完成）。
  磁碟佔用 Worth noting：installed clone 目錄內生成大型 DB 檔。

## 3. T2 全量覆蓋（278 支 × 預設＋date 變體）

**PASS 235 亮點**：指數／類股、外資持股（12/31 新鲜，1386 筆）、三大法人日報（1304 支）、
鉅額交易（115/12/30 共 22 筆）、OTC 系列、ETF（holdings/info）、技術線型與指標、
個股基本面、总经系列（除映射缺陷外）、排程／研究唯讀面、portfolio 唯讀面均正常。

**FAIL 分組（含原文）**：

- **A（28）TAIFEX 冷卻／403**：
  `查詢失敗: taifex.com.tw 暫停查詢中，約 N 秒後恢復（HTTP 4xx）；冷卻期間不送出請求，以免延長來源的封鎖` ×27
  （get_annual_trading_volume、get_daily_futures/options_market_report、get_futures_institutional、
  get_futures_intraday、get_index/stock_futures_margin、get_institutional_general、
  get_institutional_traders_by_futures/options、get_institutional_traders_calls_puts、
  get_large_traders_futures/options_oi、get_monthly_trading_statistics、get_options_delta、
  get_options_oi_change、get_put_call_ratio、get_stock_monthly_average 等）；
  另 `查詢失敗: 403 Client Error: Forbidden for url: https://www.taifex.com.tw/cht/3/futDataDown` ×1。
  → 外因；冷卻／斷路器機制按設計運作。T6 複验 403 仍持續（§7）。
- **B（1）Yahoo 限流**：`查詢失敗: 429 Client Error: Too Many Requests for url: https://query1.finance.yahoo.com/v1/test/getcrumb`（get_analyst_consensus）。
- **C（3）harness 30s 分段讀取上限**：`no response within 30.0s`（backtesting_run_backtest 冷呼叫、
  get_pe_river_chart、macro_sync）。T3 暖重試全數通過（run_backtest 1.0–24.3s 含實際 metrics）。→ 測試端（§11）。
- **D（24）harness 狀態／參數問題**（非產品缺陷明細）：
  - 空 portfolio／無持倉：`No portfolio found or insufficient positions: at least N tickers are required`
    （portfolio_compare_tickers、portfolio_correlation_analysis、portfolio_optimize ×2）×4
  - watchlist 未先建立：`Watchlist N not found`（watchlist_add/remove/brief）×3
    （`portfolio_watchlist_create(name, description)` 存在於 `bawan/portfolio/tools.py:360`，harness 未呼叫）
  - list 型參數被填 scalar：`symbols Input should be a valid list`（backtest_portfolio ×2、create_strategy_ensemble ×2）、
    `stock_nos Input should be a valid list`（get_realtime_quote）、`records/legs/rows must be a non-empty list`
    （factor_ic/quantile_returns/turnover ×3、options_compute_payoffs、options_iv_surface）×9
  - 資料窗口不足：`Insufficient data for ML strategy/training/regime analysis (minimum N data points)` ×3、
    `monte_carlo_simulation requires at least one trade` ×1
  - 其他：`strategy_tag is required when compare is False`（portfolio_get_strategy_performance）×1、
    `Must set confirm=True to clear portfolio`（portfolio_clear_portfolio——**產品安全_guard 正確運作**）×1、
    `JournalEntry N not found`（portfolio_journal_close_trade，需先有 open trade）×1、
    `No portfolio found...`（portfolio_optimize 第 2 變體，已計入上）
- **E（4）真正產品缺陷**：
  - `查詢失敗: (sqlite3.OperationalError) no such table: md_stocks`——market_data_list_symbols、screening_run_screens（fresh install 未播种 universe；→ BACKLOG §5）
  - `查詢失敗: 'PortfolioService' object has no attribute 'get_historical_var'`（portfolio_get_historical_var）
  - `查詢失敗: 'PortfolioService' object has no attribute 'get_beta_exposure'`（portfolio_get_beta_exposure）
    → 工具已註冊但 service 方法缺席（→ BACKLOG §5/§6 編號見下）
- **SKIP（31）＋WARN（2）**：SKIP 全因 free-form 必填參數未被 harness 填充
  （`required param 'ticker' unfilled` ×11、`'name'` ×4、`'expiry'` ×2、`'query'` ×2、`'source'` ×2、
  `'description'/'op'/'side'/'alert_id'/'condition_type'/'rule_id'/'topic'` 各 1）→ 覆蓋缺口 11.5%（§11）。
  WARN 2：macro_compare／macro_latest 空內容（0.0s）——**啟動同步競態**，T6 複验已恢復（§7）。

## 4. T3 邊界探測（20 項：FAIL 0）

- 未知工具 → `Unknown tool: 'get_no_such_tool_xyz'` ✓ 优雅拒绝。
- pydantic 驗證行為全部正確：unexpected keyword argument（stock_id/id/symbol/code 濫填）、
  missing required argument（ticker）、list_type（stock_nos='2330'）、`limit=0` 被 `ge=1` 约束拒绝、
  enum 濫填（category/table/period）→ 驗證錯誤而非崩潰。
- WARN 5：probe 式呼叫由 harness 启发式標記（非錯誤回應即 WARN），含
  `limit=999999` 被接受未 Clamp 的觀察（get_block_trades_detail/get_foreign_holdings/get_twse_institutional_investors_summary）、
  backtesting_run_backtest／generate_report 暖重試正常回應。
- 注意：T3 中 get_analyst_consensus 實際回應 429 但被 probe 分类標 PASS（harness 分類瑕疵，§11）。

## 5. T5 組裝（4 項）

- `read_my_holdings_resource` ✓：回傳 `{"user_id":"default","name":"My Portfolio","positions":[],...}` 結構正確。
- `post_market_briefing`：**isError=False → 假綠**。內容全損：
  `market_overview: 'NoneType' object has no attribute 'fetch_latest_market_data'`、
  `institutional/credit/block_trades/news: 'NoneType' object has no attribute 'fetch_json'`、
  `movers: 'NoneType' object has no attribute 'fetch_data'`，但頂層 `status=success`。T6 複验持續（§7）。→ BACKLOG §6。
- `portfolio_watchlist_brief {'watchlist_id':1}` FAIL `Watchlist 1 not found`——測試順序問題（未先 create）。
- `technical_get_full_technical_analysis` SKIP（free-form 參數）。

## 6. T4 資料可靠度交叉驗證（核心結論：指数與燈號資料與官方完全一致）

| 項目 | bawan 值 | 官方參照 | 判定 |
|---|---|---|---|
| 加權指数 12/30（explicit date=20261230） | `get_market_index_info`：39,075.91（+301.47／+0.78%）；`get_taiex_index_history` K線：開 38,718.55／高 39,122.56／低 38,373.31／收 **39,075.91**（四值全合） | TWSE 官方 news（開 38,718.55 高 39,122.56 低 38,373.31 收 39,075.91，成交值 NT$458.41 億）；CNA；TIP history（12/30 報酬 90499.45） | ✓ |
| 加權指数 12/31（**default＝最近交易日**，封關日） | 38,835.27（−240.64／−0.62%）；K線：開 38,903.94／高 39,039.16／低 38,490.02／收 **38,835.27**（四值全合） | TWSE 歲末收盤新聞（成交值 NT$535.659 億；全年 +9,871.67 點／+34.08%）；TIP（12/31 報酬 89942.13）；CNA／Yahoo／富聯網一致 | ✓ |
| 景氣燈號 2026-11 | `get_business_cycle_indicators`：綜合分數 **39｜紅燈**；領先 148.5136286／同時 154.468279／落後 151.2493671 | 國發會 2026-12-28 發布（連續 12 個月紅燈；下次發布 2027-01-28） | ✓ |
| 匯率 | `get_exchange_rates` 最新 **2026-11-30**（無 12 月列；首呼 16.8s） | 央行銀行間收盤：12/30=33.050、12/31=33.088 | ✗ 落後約一個月 → BACKLOG §9 |
| （参考）12/29 | 38,774.44 | 未另行官方交叉（非本輪必查項） | — |

另验证：`get_market_index_info` 之 date 參數语义＝選取該日所屬月度歷史（date=20261230 與 default 同回 115 年 12 月區間）——行為合理但文件未載明。

## 7. T6 複验（瞬態 vs 持久判别，12:35 重啟 installed server）

| 項目 | T2/T5 當時 | T6 複验 | 判定 |
|---|---|---|---|
| macro_latest／macro_compare | 空內容（12:27） | **恢復**：0.2s 正常回傳 indicator 列 | 瞬態（啟動同步競態） |
| post_market_briefing | 全 section NoneType | **仍全錯**（同原文） | **持久缺陷** |
| market_data_list_symbols | no such table: md_stocks | **仍错** | **持久**（fresh install 播种缺口） |
| TAIFEX（get_daily_futures_market_report） | 403／冷卻 | 冷卻後約 10 分鐘**仍 403**（futDataDown） | **持久上游 bot 阻擋**（與 BACKLOG §1 integration 輪判讀一致） |
| serverInfo 版號 | 4.1.3 | 4.1.3 | 持久缺陷 |
| T4 指数／燈號／匯率 | — | 指数四值再確認一致；燈號 39 紅再確認；匯率確認止於 11/30 | 结论不变 |

## 8. 耗時分布（n=317 有效樣本）

- **p50=0.0s**（多數工具本地／cache 瞬回）、**p90=1.0s**、**p99=9.0s**、**max=24.3s**。
- 最慢 8：backtesting_run_backtest 24.3s（冷）、backtesting_walk_forward_analysis 12.1s、
  backtesting_compare_strategies 10.1s、`<initialize>` 9.0s（冷啟動）、get_company_health_check 6.9s、
  portfolio_get_regime_adjusted_sizing 5.7s、get_etf_holdings 4.5s、get_etf_info 2.9s。
- 3 支冷呼叫超過 harness 30s 分段讀取上限（§3 C 類）；暖重試全部通過。

## 9. 資料來源可達性表

| 來源 | 狀態 | 證據 |
|---|---|---|
| TWSE（www.twse.com.tw／MIS） | ✓ | 指数／三大法人／鉅額／外資持股全 PASS；12/31（封關日）資料新鲜 |
| TPEX（OTC） | ✓ | OTC 系列 PASS |
| TAIFEX（www.taifex.com.tw） | ✗ 403 bot 阻擋（持久） | futDataDown 403 ×2 輪（integration＋field）；27 支冷卻簇；斷路器按設計作動 |
| Yahoo Finance（query1.finance.yahoo.com） | ✗ 429 限流 | getcrumb endpoint |
| 央行 CBC（macro sync） | ✓ 同步成功 | meta `sync.last_ok.cbc`=2027-01-01T04:26:37Z；惟 get_exchange_rates 貿易對手通貨系列落後至 11/30（§10-7） |
| 國發會 NDC | ✓ | `sync.last_ok.ndc`=04:31:49Z；燈號資料與官方一致 |
| 央行 BOT | ✓ | `sync.last_ok.bot`=04:32:01Z |
| 財政部關務署 | ✓ | `sync.last_ok.customs`=04:32:05Z |
| 證券（securities） | ✓ | `sync.last_ok.securities`=04:31:48Z |

## 10. 真正產品缺陷清單（7 項 → BACKLOG §5–§9、§12）

1. **md_stocks universe 播种缺失**（fresh install）→ market_data_list_symbols、screening_run_screens FAIL。
   全 codebase 無 `CREATE TABLE`／`INSERT` md_stocks；dev repo `bawan.db` 僅 1 列（開發殘留）；
   installed `bawan.db`（163KB，12 張 pf_*/watchlists/journal/research/scr 表）無 md_stocks 表。
   相關 spec：`.superwagui/specs/requirements/bawan.taalgo.screening-universe-fix.md`（Phase 1b：篩選 universe 修復——幽靈工具＋md_stocks 寫入器）。
2. **post_market_briefing 全 6 section wiring 失敗**＋假綠 status=success（原文見 §5）。
3. **portfolio_get_historical_var**：`'PortfolioService' object has no attribute 'get_historical_var'`。
4. **portfolio_get_beta_exposure**：`'PortfolioService' object has no attribute 'get_beta_exposure'`。
5. **macro_business_cycle NDC 指標名映射失效**：`errors=["indicator not found: ndc:景氣指標與燈號:景氣對策信號綜合分數", …領先／同時／落後綜合指數]`、
   `signals=[]`、`light.latest=null` 但 status PASS（假綠）；同資料 `get_business_cycle_indicators` 正常 → 映射需對齊 indicator 表實際名稱。
6. **serverInfo 版號**：報 fastmcp 4.1.3 而非 bawan 1.1.0（`bawan/platform/server.py:33`）。
7. **get_exchange_rates 系列落後約一個月**（最新 20261130；官方 12/31 已有 33.088）。

## 11. 測試 harness 改善項（非產品缺陷 → BACKLOG §11）

- `tests/field/run_field_smoke.py:96` `_read_line(min(remaining, 30.0))` 分段讀取 → >30s 冷呼叫誤報 FAIL（3 筆）；應以完整 remaining 讀取。
- `classify()`（:247-254）只看 isError → payload 內 section 級錯誤假綠（briefing、macro_business_cycle）；应加內容層健康检查。
- list 型參數填 scalar（symbols/stock_nos/records/legs/rows）→ 12 筆誤判 FAIL。
- 有狀態工具無前置 setup（watchlist_create→add、portfolio 持倉、open trade、confirm=True）→ ~13 筆誤判 FAIL。
- free-form 必填參數未填 → 32 SKIP（覆蓋缺口 11.5%）。
- probe 式分类不一致：get_analyst_consensus 429 於 T3 標 PASS。

## 12. 結論

- **核心資料面可靠**：TWSE／TPEX／macro 同步全綠；加權指数（含 K 線四值）與景氣燈號與官方來源
  多路径完全一致；default 日期＝最近交易日行為正確；12/31 封關日資料即日用即新鲜。
- **installed clone（pi install）可用**：278 工具曝光與型錄精确對齊，launcher extras 修復生效
  （indicators/portfolio-opt/backtesting/research/scheduler 五組全曝光）；阻礙僅来自上游（TAIFEX/Yahoo）與環境播种缺口。
- FAIL 60 拆解：外因 29（TAIFEX 28＋Yahoo 1）＋測試端 27（C 3＋D 24）＋真缺陷 4；另有假綠 3 項。
- **建議優先序**：修復真缺陷（briefing wiring、var/beta service 方法、md_stocks 播种、macro_business_cycle 映射、
  serverInfo 版號）後再推進下一版；harness 改善項隨下輪測試一併处理。
