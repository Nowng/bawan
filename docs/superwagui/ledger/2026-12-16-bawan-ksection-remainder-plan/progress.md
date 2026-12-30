# SDD ledger — plan: /mnt/md0/raid0_home/sensei/works/stock/bawan/2026-12-16-bawan-ksection-remainder-plan.md

## Rulings
- R1 (project convention, user "Native 執行"): work directly on **master** in bawan-mcp (all prior phases — KF-C, IF-B1–B5, Closeouts — shipped direct-to-master with conventional commits). No feature branch.
- R2 (user m12911): Q1 port ALL 19 ESG entries (incl. L_20/L_17/L_15); Q2 port financials×1; Q3 port broker×9; Q4 fix FEATURE-MAP.md:161 stale note.
- R3: Contract §3 spec-node human-confirm gate applies to Task 1 nodes; KF-C precedent used as template.

## Setup
- [x] sdd-workspace created; TDD skill loaded; pre-flight scan done (ref esg.py 145L / broker.py 77L / financials.py 116L exist; no broker module in bawan; no interface conflicts).

## Task log
- Task 1 (spec nodes): created 3 nodes in store (status generated → under_review):
  - bawan.marketdata.company-esg-remainder-batch ← TWSEMCPServer/tools/company/esg.py:9-50 (SIMPLE_ESG_TOOLS, 19 entries)
  - bawan.marketdata.company-financials-supervisor-acknowledgment ← TWSEMCPServer/tools/company/financials.py:48-49 (t187ap31_L)
  - bawan.marketdata.broker-tools-batch ← TWSEMCPServer/tools/broker.py:9-70 (BROKER_TOOLS, 9 entries)
  - verify_citations 3/3 passRate 1.0 (digests computed per wagui convention: LF, per-line trimEnd, join \n, sha256 — reproduced in python).
  - NOTE: financials.py has 4 SIMPLE entries; other 3 already ported (bawan P3E_COMPANY_TOOLS :46-50) — only t187ap31_L deferred (ref :48-49).
- Task 1 remaining: HUMAN CONFIRM GATE (contract §3) — paused for user; then review_submit confirm ×3.Task 2: complete (commits 5d2a7cb..317cac8, tests: bash -c 'PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/contract/test_company_esg.py -q' → exit 0 — 11 passed in 4.96s (log: task-2-tests.log))
Task 3: complete (commits 317cac8..88af4e3, tests: .venv/bin/pytest -q tests/contract/test_company_esg.py → exit 0 — 48 passed in 23.66s (log: task-3-tests.log))
Task 4: complete (commits 88af4e3..3adf6dd, tests: .venv/bin/pytest -q tests/contract/test_company_financials.py → exit 0 — 13 passed in 5.46s (log: task-4-tests.log))
