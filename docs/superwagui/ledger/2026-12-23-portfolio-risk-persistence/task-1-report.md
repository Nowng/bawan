# Task 1 Report — types.py 三個新 Pydantic model

**Date:** 2026-12-23
**Branch:** 2026-12-23-portfolio-risk-persistence
**Status:** DONE_WITH_CONCERNS (concerns are informational; work is complete)

## What was done

Added three Pydantic v2 models to `bawan/portfolio/types.py`, inserted after
`RiskAlertsResult` (before `WatchlistPayload`), exactly per the task brief:

- `RiskSnapshotSaved` — snapshot_id, captured_at, total_value, max_sector_pct,
  portfolio_var_95, portfolio_var_99, total_pnl, position_count,
  alerts_upserted, alerts_deduped (all str/float/int as specified).
- `RiskAlertRecord` — persisted pf_risk_alerts row; `acknowledged_at` and
  `acknowledged_by` optional (`str | None = None`).
- `AlertHistoryResult` — `alert_count: int`, `alerts: list[RiskAlertRecord]`.

Added the required provenance comment
`# bawan addition: risk persistence models, not in upstream maverick`
(the file docstring carries the "verbatim port" note), plus per-class
"(bawan addition)" docstrings as in the brief.

Added the three brief tests verbatim to `tests/portfolio/test_types.py`
(inline imports per the brief): `test_risk_snapshot_saved_defaults`,
`test_risk_alert_record_optional_ack`, `test_alert_history_result_carries_list`.

## TDD evidence

### RED — before implementation

Command: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`

```
E       ImportError: cannot import name 'RiskSnapshotSaved' from 'bawan.portfolio.types' (...)
E       ImportError: cannot import name 'RiskAlertRecord' from 'bawan.portfolio.types' (...)
E       ImportError: cannot import name 'AlertHistoryResult' from 'bawan.portfolio.types' (...)
=========================== short test summary info ============================
FAILED tests/portfolio/test_types.py::test_risk_snapshot_saved_defaults - Imp...
FAILED tests/portfolio/test_types.py::test_risk_alert_record_optional_ack - I...
FAILED tests/portfolio/test_types.py::test_alert_history_result_carries_list
3 failed, 50 passed in 0.08s
```

### GREEN — after implementation

Command: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_types.py -q`

```
.....................................................                    [100%]
53 passed in 0.05s
```

### Lint / format gates

- `ruff check bawan/portfolio/types.py tests/portfolio/test_types.py` → All checks passed!
- `ruff format --check` (both files) → 2 files already formatted

### Regression sanity (not required by brief, run for safety)

`PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/ -q`
→ `508 passed, 8 deselected in 4.20s` — no collateral damage.

## Files changed

- `bawan/portfolio/types.py` (+3 classes, +1 provenance comment)
- `tests/portfolio/test_types.py` (+3 tests; ruff format inserted a blank line
  after each inline import — the only deviation from the brief's literal code)

## Commits

- BASE: `95fd219` (chore: integration round — P5 lint/typing modernization + sqlite URI guard + ruff config)
  — per the ledger's preflight record. NOTE: the task message stated
  "Task 1 BASE = 71595e2", but that SHA does not exist in this repository
  (`git cat-file -t 71595e2` → fatal: Not a valid object name). The ledger
  (`ledger.md` preflight) records BASE = 95fd219, which is the actual
  pre-task HEAD of this branch; used that instead of fabricating.
- HEAD: `8c7eae8dc403e44a615b158db8ad6a1333dda618`
  — `feat(portfolio): add risk persistence pydantic models`
- Range: `95fd219..8c7eae8`

## Self-review findings

- Completeness: all brief requirements met (3 models, exact field names/types,
  optional ack fields, bawan-addition annotation, 3 tests, exact commit message).
- Quality: naming follows file conventions; ruff check + format clean;
  `Any`/`BaseModel` already imported in types.py — no import churn.
- Discipline: only the two brief-named files touched. Untracked `bawan.db`
  left untouched (not staged).

## Concerns

1. BASE SHA discrepancy as noted above (71595e2 not in repo; ledger says 95fd219).
2. Minor: ruff format required a blank line after the inline imports in the new
   tests (brief code had none). Semantics unchanged; needed to pass the repo's
   format gate.