# Release Plan — v1.2.0（2027-01 改善版）

> 來源：2027-01-01 field 完整輪（`docs/field-test-report-2027-01-01.md`）逐筆 triage＋
> `docs/BACKLOG.md` §1–§12。本版目標：**消除所有「真缺陷／假綠」類問題**，並把
> pre-release 實機測試固定為發版流程的一環（runbook 已落地：`docs/pre-release-testing.md`）。
> 開發方式：每項走 superwagui 管線（CLARIFYING→specs→plan→TDD→verify→review），
> 先紅後綠；完成後以 runbook 重跑 field 完整輪作為發版 Gate。

## 0. 範圍總覽

| 優先級 | 項目 | BACKLOG | 性質 |
|---|---|---|---|
| P0-1 | serverInfo 回報 bawan 版號（非 fastmcp） | §9 | 真缺陷（小） |
| P0-2 | 組合服務注入缺失→假綠修除（get_historical_var／get_beta_exposure 等 4 支） | §7 | 真缺陷 |
| P0-3 | briefing 群組 service 注入 None（market_overview／institutional／credit／block_trades／news／movers） | §6 | 假綠（payload 級） |
| P0-4 | macro_business_cycle NDC 指標名映射失效（4 支指標 not found） | §8 | 真缺陷 |
| P1-1 | 關稅署→關務署正名（code 殘留 6 檔）＋spec re-anchor | §3 | 正名／文件一致性 |
| P1-2 | md_stocks 播種路徑（screening universe 無資料來源） | §5 | 缺口 |
| P1-3 | brokerflow 2 工具型錄/extras 設計裁示 | §4 | 設計裁示 |
| P2-1 | 資源命名不一致（`_my_holdings_resource` vs `portfolio://my-holdings`） | §12 | 低優先 |
| P2-2 | exchange_rates 落後之緩衝策略（央行公布延遲 1–2 個交易日） | §12 | 低優先（外因緩衝） |
| 監控 | TAIFEX futDataDown 403／MOPS pub 空資料 | §1、§2、§10 | 外因（非本版修復範圍，持續追蹤） |
| ✅ 已完成 | harness 六項改善＋write 守則＋runbook 入流程 | §11 | 本輪已落地 |

## 1. P0-1 serverInfo 版號（quick win）

- **現況**：`bawan/platform/server.py:33` `mcp = FastMCP("bawan")` 未傳 version；
  `initialize` 回 `serverInfo.version='4.1.3'`（fastmcp 函式庫版，pyproject.toml:7 pin）。
- **修法**：以 `importlib.metadata.version("bawan")` 讀自身版號，失敗 fallback 到
  `package.json` version；傳入 FastMCP。
- **驗收**：field 輪 T0 `initialize` 的 `serverInfo.version`＝`package.json` version；
  integration test 補斷言。
- **工時估算**：S（≤1 小時含測試）。

## 2. P0-2 PortfolioService 缺方法（4 支工具 404 級錯誤）

- **現況**：`bawan/portfolio/tools.py:287,306,319,342` 註冊了
  `get_historical_var`／`get_beta_exposure` 等工具，但 PortfolioService 無對應方法
  → 呼叫即失敗。無 spec 覆蓋（實作與規格脫節＝drift 溫床）。
- **修法**：二選一（CLARIFYING 階段裁示）：
  - A. 補齊 service 方法（Historical VaR／Beta 演算法——README 階段史 #6 宣稱已交付，
    可能實作在別處未接線）；
  - B. 若功能重疊，移除重複註冊並補 spec。
- **驗收**：4 支工具 field 輪 PASS＋unit test（紅先導）＋spec 補登（citations）。

## 3. P0-3 briefing 群組假綠（service 注入 None）

- **現況**：`post_market_briefing` 回傳 `status=success` 但各 section 內含
  `'NoneType' object has no attribute 'fetch_latest_market_data'`（market_overview）、
  `fetch_json`（institutional／credit／block_trades／news）、`fetch_data`（movers）
  ——top-level 假綠掩蓋 service 未注入。
- **修法**：定位 briefing 組裝器（`bawan/market_data/` 或 registry 注入點）；
  補齊 dependency injection；組裝器對 None service 改為「section 級錯誤顯式回報」
  （degraded section 帶 error 欄），不得吞錯。
- **驗收**：field 輪 `post_market_briefing` PASS 且所有 section 有資料；
  刻意注入 None 的 unit test 證明 degraded 路徑顯式化。

## 4. P0-4 macro_business_cycle NDC 指標名映射

- **現況**：`get_business_cycle_indicators` 回 4 支 not found
  （景氣對策信號綜合分數／領先指標綜合指數／同時指標綜合指數／落後指標綜合指數）；
  macro.db indicator 表 279 列存在對應資料（`get_business_cycle_indicators` 基本盤正常，
  2026-11＝39 紅燈）→ 指標名映射表與 DB 實際名稱脫節。
- **修法**：對齊映射表與 macro.db 實際指標名（含歷史別名）；映射表加契約測試
  （每個引用名必須能在 DB 解析）。
- **驗收**：field 輪 `macro_business_cycle` 無 not found；契約測試綠。

## 5. P1-1 關稅署正名（code 殘留）

- **現況**：README 已正名（財政部關務署），但 code 殘留「關稅署」6 檔：
  `bawan/platform/registry.py:50,53`／`bawan/macro/tools.py:311`／
  `bawan/macro/parsers/customs.py:1`／`bawan/macro/__init__.py:4`／
  `skills/bawan/SKILL.md:2277`／`skills/bawan-macro-analysis/SKILL.md:14`。
- **修法**：全域替換＋受影響 spec citations re-anchor（路徑／內容 digest 變）。
- **驗收**：`spwg verify` 全綠（citations＋drift）；grep 無殘留。

## 6. P1-2 md_stocks 播種路徑

- **現況**：`md_stocks` 表無任何 CREATE TABLE／INSERT 路徑（全 codebase grep 實證）；
  消費端（universe／screening／price_history）依賴它 → screening 類工具實際無股票池。
  installed clone 的 db 12 表中無 md_stocks。
- **修法**：實作播種（TWSE/TPEx 上市櫃股票清冊同步——既有 sources 堆疊可復用），
  含排程/手動兩種觸發；spec 先行（CLARIFYING→specs）。
- **驗收**：播種後 `md_stocks` 有資料；screening 類工具 field 輪結果改善；
  integration test 補 smoke。

## 7. P1-3 brokerflow 型錄/extras 裁示

- **現況**：`get_broker_branch_ranking`／`get_broker_branch_summary`
  （`bawan/brokerflow/tools.py:114`）不在 278 型錄、維持 opt-in extra——設計意圖未載明。
- **修法**：維護者裁示（進型錄＋新 extras？维持 opt-in＋文件化？裁示結果寫入 spec
  （design-decision）與 BACKLOG §4 結案。
- **驗收**：裁示記錄入 ledger；若進型錄則型錄數與曝光面 reconcile 更新。

## 8. P2（低優先，可延）

- **P2-1 資源命名**：`bawan/portfolio/tools.py:445,541` name 與 uri 不一致
  （`_my_holdings_resource` vs `portfolio://my-holdings`）——統一命名＋SKILL.md/README 補載。
- **P2-2 exchange_rates 落後緩衝**：央行公布延遲 1–2 個交易日；考慮 fallback
  （最後已知值＋ staleness 標記），避免「最新日期缺值」被誤讀為工具缺陷。

## 9. 外因監控（非本版修復）

- **TAIFEX futDataDown 403**（§1、§10）：上游阻擋；circuit breaker 冷卻機制作動正常。
  持續追蹤；若長期化，評估改由 TWSE 公開資訊觀測欄位替代（另開 CLARIFYING）。
- **MOPS pub 空資料**（§2）：2025-07 後 pub 空白；追蹤上游恢復。
- 兩者均不得計入本版發版 Gate 阻塞（runbook §7 已明定外因不阻塞）。

## 10. 發版流程（v1.2.0）

1. 版號：`package.json` 1.1.0 → **1.2.0**（P0 全數落地後）。
2. 每項 P0/P1：superwagui 管線（CLARIFYING→SPEC_BINDING→PLANNING→TDD→VERIFYING→
   REVIEWING→FINISHING）；commit 粒度＝一項一 commit。
3. 全項完成後：`uv run pytest`＋`spwg verify` 全綠 →
   **跑 `docs/pre-release-testing.md` 完整輪**（含 T4 交叉驗證）→
   發版 Gate 逐項勾選 → push tag。
4. 報告：`docs/field-test-report-<發版日>.md`；BACKLOG 對應條目標記 resolved。

## 11. 驗收矩陣（摘要）

| 項目 | 紅（修前） | 綠（修後） |
|---|---|---|
| P0-1 | serverInfo=4.1.3 | serverInfo=1.2.0 |
| P0-2 | 4 工具 isError | 4 工具 PASS＋unit |
| P0-3 | briefing section NoneType | 全 section 有資料／degraded 顯式 |
| P0-4 | 4 指標 not found | 0 not found＋契約測試 |
| P1-1 | grep 關稅署 6 檔 | 0 殘留＋verify 綠 |
| P1-2 | md_stocks 無資料 | 有資料＋screening 改善 |
| P1-3 | 裁示未記錄 | design-decision spec＋ledger |
