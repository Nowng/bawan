# SDD ledger — plan: docs/superpowers/plans/2026-12-24-p1-roadmap.md

## Pre-flight scan

- Shared interfaces across tasks:
  - `tests/macro/test_tools_registration.py` count assertion + `skills/bawan-mcp.md` index — Tasks 1–4 all touch them; run sequentially in plan order (267→268→269→270→271). No conflict as long as tasks execute in order.
  - `bawan/platform/registry.py` SOURCE_TAGS — only Task 3 adds `bawan.briefing` entry; other tasks don't touch registry.
  - No other shared modules: each task creates its own new module(s) + touches exactly one existing tools.py.

## Task log

Task 1: complete (commits 8afdb38..a62b76d, tests: .venv/bin/pytest tests/derivatives/options/ tests/macro/test_tools_registration.py -q → exit 0 — 151 passed in 4.68s (log: task-1-tests.log))
Task 2: complete (commits a62b76d..793dbf9, tests: env PATH=/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/.venv/bin:/home/sensei/.bun/bin:/home/sensei/.cargo/bin:/home/sensei/.local/bin:/usr/local/cuda/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin:/usr/games:/usr/local/games:/snap/bin:/home/sensei/miniforge3/bin/:/mnt/md0/raid0_home/sensei/.lmstudio/bin:/mnt/md0/raid0_home/sensei/.lmstudio/bin .venv/bin/pytest tests/technical/test_patterns.py tests/technical/test_patterns_contract.py tests/technical/test_talib_tools.py tests/contract/test_technical_tools.py tests/contract/test_technical_init.py tests/macro/test_tools_registration.py -q → exit 0 — 95 passed in 5.12s (log: task-2-tests.log))
Task 3: complete (commits 793dbf9..0cf3527, tests: .venv/bin/pytest tests/briefing tests/macro tests/platform -x -q → exit 0 — 190 passed; tests/contract -x -q (PATH+venv/bin) → exit 0 — 934 passed; ruff → clean; lint-imports → 13 kept)
Task 4: complete (commits 0cf3527..65a1654, tests: PATH+venv/bin .venv/bin/pytest tests/backtest tests/macro tests/platform tests/briefing -q → 583 passed; lint-imports → 13 kept 0 broken; ruff check bawan/ tests/ → clean; contract: 18 passed tests/backtest/test_screener_bridge{,_contract}.py)
Task 5: complete (gates: PATH+venv/bin pytest -q → 3565 passed/223 deselected/1 xfailed; ruff check bawan/ tests/ clean; lint-imports 13 kept 0 broken; wagui citations 9/9 verified（registry.source-tags citation 行號修正 :81-86→:95-102）; ledger: docs/design/2026-12-24-p1-roadmap-ledger.md)
