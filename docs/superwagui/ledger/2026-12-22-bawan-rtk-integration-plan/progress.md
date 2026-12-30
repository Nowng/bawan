# SDD ledger — plan: /home/sensei/works/stock/bawan/2026-12-22-bawan-rtk-integration-plan.md

## Rulings

- Ruling (pre-flight): 直接在 master commit —— design §5（使用者核准之 spec）明載「bawan 慣例 direct commit master」＝spec 級同意，不另開 worktree/branch。if-wrong cost: 低（commit 可 revert；repo 本無分支保護）。
- Ruling (pre-flight): bawan.db untracked 為本機資料庫，非本次 work 產物，不动/不 commit。if-wrong cost: 低。

## Pre-flight interface scan（plan Interfaces 逐條）

- Task 1 (market_data_list_symbols)：獨立網域（history/＋market_data/tools.py），無下游依賴。無衝突。
- Task 2 → Task 5：generate_signals(14 型) 由 Task 2 產出、Task 5 export helper 消費；順序已定 Task 2 先。無衝突。
- Task 2／3／5 同改 bawan/backtest/tools.py：各自新增獨立工具（list_strategies 過濾／generate_report／export_signals），無重疊 hunk；逐 Task commit 串行。無衝突。
- Task 3 → Task 5：run_research_loop prompt 文本引用 backtesting_generate_report 工具名（Task 3 已註冊）。順序已定。無衝突。
- Task 4 → Task 5：prompt 引用 research_loop_* 4 工具名（Task 4 已註冊）。順序已定。無衝突。
- Task 4 改 registry.py SOURCE_TAGS／db.py create_all：與既有 scheduler/portfolio 先例平行，無其他 Task 觸碰。無衝突。

## Task log

(每 task 完成時以 task-done 自動 append)
### Task 1 — market_data_list_symbols (rtk A1 port) ✅ 2026-12-22
- commit: `e9e565e` (master) — feat(market_data): add market_data_list_symbols tool (rtk A1 port)
- RED: `ImportError: cannot import name 'symbols' from 'bawan.market_data.history'`（功能缺失，正確原因）
- GREEN: tests/market_data/ 46 passed；全量 3343 passed, 221 deselected, 1 xfailed（3:34）
- 產物: bawan/market_data/history/symbols.py（SQL verbatim data.py:56-64；error-dict 契約；_iso 日期正規化）；history/__init__.py Phase 1b lazy 區塊接線；tests/market_data/test_symbols_tools.py 5 測試
- Ruling: `uv run` 不可用——bawan-mcp[portfolio-opt] extra requirements unsatisfiable（既有環境問題，非本次改動）→ 測試改用 `.venv/bin/python -m pytest`（等價）。if-wrong cost: 低。
- Ruling: 未Activate venv 時 .venv/bin 不在 PATH → 5 個 test_layers 假失敗（lint-imports not on PATH）；全量跑法前綴 `PATH="$PWD/.venv/bin:$PATH"`。非真實失敗。if-wrong cost: 低。
- 計數同步（Review Focus #2）: test_history_simple.py HISTORY_GROUP_TOOLS +market_data_list_symbols；test_tools_registration.py 254→255（comment +1 symbols (rtk A1)）。
