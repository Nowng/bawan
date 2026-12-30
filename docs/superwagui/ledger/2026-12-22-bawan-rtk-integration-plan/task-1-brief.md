> **From the plan header.** Its Global Constraints bind this task. The
> rest is context for the whole plan, not work for this task: your
> requirements are the Task 1 section after the line of dashes.

# bawan ← parallel-rtk 整合實施計劃 — 工具整合＋RD-Agent 研究循環

**Goal:** 把 parallel-rtk 的 7 工具判定表落地進 bawan（A1 symbols 工具、+2 策略模板、list_strategies 過濾、generate_report），並建 RD-Agent 研究循環（ledger 網域 4 工具、export_signals、run_research_loop prompt、playbook）；工具數 254→261、prompts 3→4，全綠。

**Architecture:** rtk 的 server.py／engine.py／data.py 直接讀取層／sweep.py 零搬移；工具全數以 bawan 命名慣例（ToolRegistrar＋discover_tool_modules）重新落地。新頂層網域 `bawan/research_loop/`（ledger 持久化＋簽名 dedup）＋ backtest 域 `reporting` 層（plotly HTML）。prompt＋playbook 即研究循環介面。移植源一律指 parallel-rtk archive repo（唯讀參照）。

**Tech Stack:** Python ≥3.12（venv 3.13）、fastmcp 4.1.3＋ToolRegistrar、SQLAlchemy Core（sync engine）、pandas/numpy、vectorbt＋plotly＋jinja2（新依賴，`[backtesting]` extra）、pytest、import-linter。

**Spec:** `/home/sensei/works/stock/bawan/2026-12-22-bawan-rtk-integration-design.md`（已核准：判定表 m01403＋「A+B 照設計做」m01530）

## Global Constraints

- repo／工作目錄：`/home/sensei/works/stock/bawan-mcp`（git，direct commit master，conventional commit 如 `feat(market_data): …`）；`/home/sensei/works/stock/bawan/` 為文件目錄（非 git），設計／plan／ledger 只落這裡。
- rtk 參照庫（唯讀，不搬移不修改）：`/mnt/md0/raid0_home/sensei/works/temp/vectorbt/parallel-rtk/` — 移植源：`src/parallel_rtk/report.py`（199 行）、`strategies.py:133-200`（S3/S7 訊號語義）、`indicators.py:225`（M4-031 %K）、`data.py`（list_symbols SQL）、`templates/report.html.j2`。
- 測試指令：`cd /home/sensei/works/stock/bawan-mcp && uv run python -m pytest <path> -q`；全量 `uv run python -m pytest -q`。Lint：`uv run lint-imports`。
- 依賴：jinja2 加入 pyproject.toml `[backtesting]` extra，然後 `uv sync --extra backtesting`。
- 錯誤契約（所有工具）：`try/except` → `{"status": "error", "error": str(exc)}  # noqa: BLE001`。
- Lazy import：package 級零 DB／網路／extra 依賴接觸（history/__init__.py Phase 1b pattern）；`backtest/tools.py` 頂層永不 import reporting。
- 註冊：新網域必須 `__init__.py` 暴露 `register_tools(registrar, client)`（discover_tool_modules 自動發現）；SOURCE_TAGS 加 `"bawan.research_loop": frozenset()`（platform/registry.py scheduler 先例 :72-74）。
- 標註：新工具一律 `readOnlyHint=True`；例外＝research_loop 4 支寫入類工具（註冊風格沿 `bawan/portfolio/tools_journal.py` 先例——實作前先讀該檔）。
- 不改既有工具簽名（唯一例外：`backtesting_list_strategies` 加可選參數 `strategy_name: str = ""`，向後相容）。
- 不引入 qlib（設計 §4）；不移動 parallel-rtk repo（§6）；不動 `stock/.wagui/stores/`。
- 測試先行：每 task 先寫失敗測試（red）→ 實作（green）→ commit；每批次獨立 commit。
- prompts：`run_research_loop` 以 `_backtesting_extra_available()` gate（platform/prompts.py，沿 run_backtest_workflow 先例）。
- 設計 §8 六件實作者裁決**已定案**（內嵌於任務步驟）：①reporting 掛 backtest 第三層（engine｜optimization｜analysis｜strategies｜reporting）；②parser 新分支插在 bollinger／"band" 分支**之前**；③strategy_name 找不到 → error dict；④findings 應用層關聯（Integer＋index，無 FK）；⑤reports/ 預設目錄 CWD 相對；⑥FEATURE-MAP.md 條件式同步（有工具計數／清單段落才改）。

## Review Focus

1. **parser "bbands" 子字串捕獲**：parser.py:68 `elif "bollinger" or "band"` 在前——"bbands breakout" 含 "band" 會被誤捕成 bollinger。新分支必須插在其**之前**；測試同時涵蓋 "bbands breakout"→bbands_breakout 與 "bollinger band"→bollinger（回歸）。
2. **計數斷言 12→14／254→261／prompts 3→4**：test_templates、test_tools_availability、tests/unit/test_platform_prompts.py（:23 names set 斷言）、README、skills/bawan-mcp.md 索引——凡斷言計數處皆會因新增而爆；每 task 同步更新自己域的計數。
3. **reporting stats 鍵適配**：rtk stats 鍵（annual_return／sharpe_ratio／total_trades…）≠ bawan 欄位名（annualized_return／sharpe／num_trades…）；profit_factor None→NaN；equity_curve／drawdown_series dict[str,float]→pd.Series；以兩種 shape 的 structural stub 測試。
4. **ledger dedup 簽名確定性**：`sha256("hypothesis|strategy|symbol|start|end|sorted(params JSON)")`——params dict 順序必須 sorted 序列化；重複 create 回 `{"duplicate": true, "existing_id": ...}` 且**不插入新列**；測試以相同 params create 兩次。
5. **export_signals warmup NaN→0.0**：factor 工具消費 `{"ticker", "date": "YYYY-MM-DD", "value": float}`——NaN 滲進 records 會破壞 IC 計算；warmup 列必須是 0.0 float；測試涵蓋 warmup 窗。

---

### Task 1 — A1：market_data_list_symbols（history 組＋1 工具）

**Files:**
- Create: `bawan/market_data/history/symbols.py`
- Modify: `bawan/market_data/history/__init__.py`（register_tools Phase 1b lazy 區塊接線 symbols）
- Test: `tests/market_data/test_symbols_tools.py`（新增）

**Interfaces:**
- Consumes: `platform.db.read_only_session_scope`／`create_engine_from_settings`（函數本體 lazy import）；schema `md_stocks`／`md_price_bars`（與 rtk SQL 同構；MD_STOCKS/MD_PRICE_BARS 定義於 `bawan/market_data/price_history_store.py:53` 附近）。
- Produces: `symbols.configure(engine)`；`symbols.register_tools(registrar)`；MCP 工具 `market_data_list_symbols()` → `{"symbols": [{"symbol","company_name","first_date","last_date","bar_count"}], "record_count": N}`（async；readOnlyHint=True；error dict 契約）。

- [ ] **Step 1: 寫失敗測試** `tests/market_data/test_symbols_tools.py`：以 tmp SQLite＋`MetaData()` create_all 建 md_stocks／md_price_bars（import 自 price_history_store），插入 3 檔（如 2330/2317/2454）各數根 bars；呼叫工具函數（注入 engine）斷言：①依 symbol 排序 ②bar_count 正確 ③first_date／last_date 為 "YYYY-MM-DD" 字串 ④record_count==3；⑤壞 engine → `{"status": "error", "error": ...}`；⑥空表 → symbols=[] record_count=0。
- [ ] **Step 2:** `uv run python -m pytest tests/market_data/test_symbols_tools.py -q` → 預期 FAIL（symbols 模組未建）。
- [ ] **Step 3: 實作** `bawan/market_data/history/symbols.py` — SQL 自 rtk `data.py` list_symbols verbatim 移植：
  ```sql
  SELECT s.symbol, s.company_name, MIN(b.date) AS first_date,
         MAX(b.date) AS last_date, COUNT(b.id) AS bar_count
  FROM md_stocks s JOIN md_price_bars b ON b.stock_id = s.id
  GROUP BY s.id, s.symbol, s.company_name ORDER BY s.symbol
  ```
  `configure(engine)` 存 engine；工具函數本體 lazy import session helper；date 序列化 "YYYY-MM-DD"。
- [ ] **Step 4: 接線** `bawan/market_data/history/__init__.py` register_tools 的 Phase 1b lazy 區塊（price_history 接線後、同一 engine 變數）：`from . import symbols; symbols.configure(engine); symbols.register_tools(registrar)`。
- [ ] **Step 5:** `uv run python -m pytest tests/market_data/ -q` → 預期全 PASS（新測試＋既有 history 測試回歸）。
- [ ] **Step 6:** `git add bawan/market_data/history/symbols.py bawan/market_data/history/__init__.py tests/market_data/test_symbols_tools.py && git commit -m "feat(market_data): add market_data_list_symbols tool (rtk A1 port)"`

---

