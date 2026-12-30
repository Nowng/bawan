> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 1 section after the line of dashes.

# K 節剩餘家族 — 移植評估與計畫（2026-12-16）

**Goal:** 补齐 K 節實際殘留的工具缺口（經运行时枚举证实，非 FEATURE-MAP 舊註記），使 bawan 與 reference 在公司資訊面達成完整等價。

**Architecture:** 沿用 KF-C 移植模式：spec 节点先行（store 人工確認閘）→ verbatim-class 位元組精確複製（僅 import 行＋ mandated header comment 可異）→ 新 `EXTRA_*` 清單＋註冊迴圈接線（不改 factory/client）→ 契約測試擴充＋行為測試（spec-table 模板）→ 文件/ledger 收尾。

**Tech Stack:** Python 3.12+ / uv / FastMCP / pytest（contract+unit+integration 三層）/ wagui spec store（`.wagui/stores/bawan`）。

**Spec:** 本文件即評估＋設計（無獨立設計文件）。約束文件：`bawan-mcp/bawan/followup-ksection-porting-contract.md`（§0 fidelity 規則、§4 接線、§5 測試、§6 gates — 全部沿用）。

## 評估（2026-12-16，运行时枚举 ground truth）

方法：两側 server 實際 build（`TWSEMCPServer/.venv/bin/python` import server / `bawan-mcp/.venv/bin/python` `build_server()`），`await mcp.list_tools()` 取 `t.name` 集合比較（腳本 `/tmp/enum_tools.py`，結果 `/tmp/ref_tools.json`、`/tmp/bawan_tools.json`）。

**结果：ref=177 支、bawan=182 支；bawan 独有 46 支全部為 maverick-native（backtesting/portfolio/research/screening/technical）；ref 有而 bawan 缺 41 支。**

### 用户指定 9 家族現況（全部實地驗證）

| 家族 | 狀態 | bawan 位置 |
|------|------|-----------|
| 新聞 | ✅ 已移植 | `market_data/company/news.py:18` get_twse_news、`:65` get_twse_events；`market_data/mops/major_news.py:111` |
| ESG | ⚠️ **部分（真缺口）** | 僅 `P3E_COMPANY_TOOLS` L_9（`market_data/company/esg.py:11-13`）＋3 支自訂篩選（`:26,:50,:84`）；**19 支 CompanyToolSpec 未移植** |
| 上市作業 | ✅ 已移植 | `market_data/company/listing.py:66-88`（4 支全） |
| 股息 | ✅ 已移植 | `market_data/market/simple.py:48` get_dividend_rights_schedule（ref `tools/trading/dividend_schedule.py` 僅 26L/1 支）；twt49u/ex_daily_q gateway 已移植；另有 bawan-native `mops/dividend.py:68` |
| 權證 | ✅ 已移植 | `market_data/trading/warrants.py` 4 支同名（`:29,:51,:68,:75`） |
| IEL | ✅ 已移植 | `market_data/market/simple.py:82` bond_redemption＋`:93` holiday_schedule |
| 法說會 | ✅ 已移植 | `market_data/mops/investor_conference.py:28` |
| 上櫃估值 | ✅ 已移植 | `market_data/otc/valuation_holdings.py:29/:64`＋注意/處置股 `otc/trading_halt.py:18/:49` |
| 市場快照 | ✅ 已移植 | `market_data/services/market_snapshot.py:98`（P2a C1；screening/portfolio 消費中） |

→ **`FEATURE-MAP.md:161` 的「K 節其餘家族…仍未移植」註記已過時/錯誤**（8/9 家族早已於 P2a–D/P3/P4 移植；KF-C 又補 15 支 ListToolSpec）。需修正。

### 41 支缺口精確分類（依 ref 定義檔案）

| 分類 | 支數 | 決策狀態 |
|------|-----|---------|
| `tools/company/esg.py` SIMPLE_ESG_TOOLS（L_8/L_19/L_13/L_16/L_20/L_17/L_15/L_18/L_14/L_12/L_11/L_10/L_7/L_6/L_5/L_4/L_3/L_2/L_1） | 19 | **P2a 衝突#1 明示延後**（`2026-12-12-bawan-p2-ledger.md:70`；`tests/contract/test_company_esg.py:8` docstring）→ 本次要補的核心 |
| `tools/company/basic_info.py`（consolidated_director/supervisor_compensation、daily_insider_trades_preannounced/untransferred、director/supervisor_compensation、governance_regulations、information_disclosure_violations、major_shareholders(t187ap02_L)、sec_regulatory_penalties、public_company_profile(t187ap03_P)） | 11 | **P2a 衝突#1 明示延後**（`test_company_basic_info.py:10-11`）→ 維持延後，除非使用者另行裁示 |
| `tools/broker.py`（get_broker_* ×8＋get_brokers_offering_regular_investment；9 支 ListToolSpec） | 9 | **無任何記錄**（非衝突#1、非排除裁示；K 節原文「全部保留」）→ 需使用者裁示 |
| `tools/company/financials.py`（get_company_financial_reports_supervisor_acknowledgment） | 1 | P2a 衝突#1 延後（`test_company_financials.py:9-10`）→ 需使用者裁示（與 ESG 同機制，建議併入） |
| `tools/trading/market.py`（get_block_trades_daily） | 1 | **明示排除**（m10825「2」；`FEATURE-MAP.md:160`）→ 不動 |

### 決策點（開工前需使用者裁示）

- **Q1（ESG 19）**：全數 19 支移植（建議；含 L_20/L_17/L_15 —— 這 3 個 endpoint 雖已被 3 支自訂篩選工具讀取，但 ref 本身也把它們列為獨立工具，工具名不衝突，fidelity 優先），或只補 16 支跳過重复 endpoints？
- **Q2（financials ×1）**：建議併入（同一 CompanyToolSpec 機制、成本約一個 step）。
- **Q3（broker ×9）**：移植或記錄排除裁示？K 節原文「全部保留」且無排除記錄，建議移植（ListToolSpec 模式與 KF-C 相同、獨立新模組）；若否，把裁示寫進 ledger。
- **Q4**：修正 `FEATURE-MAP.md:161` 過時註記（建議，隨收尾任務）。

## Global Constraints

- Reference 樹（`TWSEMCPServer/`）為 READ-ONLY oracle；verbatim-class 位元組精確複製，僅許 import 行與 mandated header comment 差異；發現 entry 有問題→STOP 回報，不得自行修正（contract §0）。
- 接線只用新 `EXTRA_*` 清單＋迴圈；不改 factory/client/registry（contract §4/§7）。
- spec 节点先於程式碼，citations 驗證 passRate 1.0，人工確認閘（contract §3；store 操作：`store_open` 需 `sourceRoot=/mnt/md0/raid0_home/sensei/works/stock`）。
- 測試指令：`cd bawan-mcp && PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest -q`（lint-imports 需在 PATH）；integration 預設排除。
- 每個任務結尾 conventional commit（orchestrator inline 執行慣例）。

## Review Focus

- t187ap46_L_* live schema 漂移（欄位改名/端點下線）→ Task 6 可選 integration smoke（fetch_or_skip）捕捉。
- 空資料路徑（`MSG_NO_DATA`／空字串回傳）→ Task 3 行為測試逐支涵蓋。
- 其他模組的 tool-name 集合/數量斷言被新註冊打破 → Task 2 契約測試更新＋Task 5 full-suite gate。
- 中文描述/endpoint 順序的 verbatim 偏差 → Task 2 diff 自檢步驟（diff 輸出貼進報告）。
- import 契約（lint-imports）→ 每任務 gate。

---

### Task 1: Spec 節點（store，人工確認閘）

**Files:**
- Create（store）: `.wagui/stores/bawan/specs/…`（經 wagui spec 工具，非直接寫檔）

- [ ] Step 1: 為 ESG-19 批次建立 spec 節點（type=impl-note 或沿用 KF-C 批次慣例），body 含 EARS 叙述＋逐支 endpoint/name，sources 引用 `TWSEMCPServer/tools/company/esg.py:9-49`（digest 用 wagui convention：LF、逐行 trimEnd、join、sha256）
- [ ] Step 2: `wagui_wg_verify_citations` 全綠（passRate 1.0）後 transition 至 under_review，請使用者確認（confirm/reject 走 review_submit）
- [ ] Step 3: 若 Q2/Q3 裁定為「移植」，各加一個節點（financials-1 引用 `tools/company/financials.py` 對應行；broker-9 引用 `tools/broker.py:9-…`）

