# Task 3 Report — Risk Persistence CRUD Helpers (`bawan/portfolio/data.py`)

- **Branch:** `2026-12-23-portfolio-risk-persistence`
- **Base:** `5c6ebad` (Task 2 — tables) → **Commit:** `26c4dda` `feat(portfolio): add risk snapshot and alert CRUD helpers`
- **Date:** 2026-12-23
- **Status:** DONE_WITH_CONCERNS (scope-conflict note below; implementation itself complete and green)

---

## 1. Scope conflict recorded (dispatch vs brief vs plan vs repo)

The dispatch described Task 3 as *"three PortfolioService orchestration methods in `service.py`"* and claimed *"Tasks 1–2 already delivered … data.py (insert_risk_snapshot/upsert_risk_alerts/list_alert_history/acknowledge_alert helpers)"*.

**This did not match the repo or the brief:**

- The brief (`task-3-brief.md`) — designated by the dispatch as *"your requirements, with the exact values to use verbatim"* — defines Task 3 as the **data-layer CRUD helpers + tests in `tests/portfolio/test_data.py`**.
- The plan (`docs/superpowers/plans/2026-12-23-portfolio-risk-persistence.md:548-581`) confirms Task 3 = data helpers (`_extract_target_key`, `insert_risk_snapshot`, `upsert_risk_alerts`, `list_alert_history`, `acknowledge_alert`) with tests in `tests/portfolio/test_data.py`.
- Repo at `5c6ebad`: `data.py` contained only the two tables (`PF_RISK_SNAPSHOTS`, `PF_RISK_ALERTS`) — **no CRUD helpers existed**. The dispatch's premise ("Tasks 1–2 already delivered helpers") was false against the repo.

**Resolution:** followed the brief + plan (mutually consistent, and matching actual repo state). No `service.py` work was performed — that appears to be a later task in the real plan. The orchestrator should reconcile the dispatch narrative. The dispatch's layers-contract warning (service.py must not import tool layer) is moot here: this task touched only `data.py` (imports from `types` only) and tests; `lint-imports` passes 13/13.

## 2. What was implemented

### `bawan/portfolio/data.py` (+157 lines, appended after `clear_positions`)

Per the brief verbatim (see §5 for the few lint-forced adaptations):

1. **`_extract_target_key(details: dict) -> str`** — dedup key derivation (`ticker` → `sector` → `position_id`, fallback `"portfolio"`). Pulled forward from Task 4 per plan line :554 (*"Task 3 的 upsert_risk_alerts 直接用這個同模組函數"*); placed before `insert_risk_snapshot` per plan.
2. **`insert_risk_snapshot(session, portfolio_id, snapshot: RiskDashboard) -> uuid.UUID`** — inserts a snapshot row; returns generated id.
3. **`upsert_risk_alerts(session, portfolio_id, alerts: list[RiskAlert], alert_date: date) -> tuple[int, int]`** — dedup on `(portfolio_id, alert_type, target_key[:100], alert_date)`; returns `(upserted, deduped)`; **ack reset only on `warning`→`critical` escalation** (Python-side check per brief design — no SQL `CASE`).
4. **`_row_to_alert_record(row) -> RiskAlertRecord`** — row→Pydantic mapping (isoformat timestamps, nullable ack fields).
5. **`list_alert_history(session, portfolio_id, alert_type=None, severity=None, date_from=None, date_to=None, unacked_only=False, limit=50) -> list[RiskAlertRecord]`** — filterable history query, newest-first.
6. **`acknowledge_alert(session, alert_id, acknowledged_by) -> RiskAlertRecord | None`** — sets ack fields + `updated_at`; returns `None` when id doesn't exist (`rowcount == 0`).

Imports added: `date` (datetime), `RiskAlert`, `RiskAlertRecord`, `RiskDashboard` (types). No new sqlalchemy imports needed (`date` was the only gap; `select`/`insert`/`update` already present).

### `tests/portfolio/test_data.py` (+130 lines, section `# -- risk CRUD helpers (Task 3) --`)

Helpers `_create_portfolio`, `_snapshot`, `_alert` + 5 tests, per brief verbatim (adaptations in §5):

1. `test_insert_risk_snapshot_roundtrip`
2. `test_upsert_risk_alerts_insert_then_update`
3. `test_upsert_risk_alerts_ack_reset_only_on_escalation`
4. `test_list_alert_history_filters`
5. `test_acknowledge_alert_sets_fields`

## 3. TDD evidence

### RED — tests written first, confirmed failing for the expected reason

```
$ PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k "snapshot or alert"
...
E       ImportError: cannot import name 'acknowledge_alert' from 'bawan.portfolio.data' (...)
tests/portfolio/test_data.py:655: ImportError
=========================== short test summary info ============================
FAILED tests/portfolio/test_data.py::test_insert_risk_snapshot_roundtrip - Im...
FAILED tests/portfolio/test_data.py::test_upsert_risk_alerts_insert_then_update
FAILED tests/portfolio/test_data.py::test_upsert_risk_alerts_ack_reset_only_on_escalation
FAILED tests/portfolio/test_data.py::test_list_alert_history_filters - Import...
FAILED tests/portfolio/test_data.py::test_acknowledge_alert_sets_fields - Imp...
5 failed, 2 passed, 32 deselected in 0.08s
```

All 5 failures are `ImportError: cannot import name '<helper>' from 'bawan.portfolio.data'` — the expected reason (helpers not yet implemented). The 2 passes are the pre-existing Task-2 table-shape tests.

*Evidence method:* the initial RED run (before implementation) showed the same 5 ImportErrors. For the verbatim capture above, `data.py` was temporarily restored from `5c6ebad` (pre-Task-3), the suite re-run, then the file restored — `git diff` confirmed the working tree byte-identical to the commit afterwards.

### GREEN — after implementing the helpers

```
$ PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k "snapshot or alert"
.......                                                                  [100%]
7 passed, 32 deselected in 0.24s

$ PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/ -q
........................................................................ [ 97%]
............                                                             [100%]
516 passed, 8 deselected in 8.32s

$ .venv/bin/lint-imports
Research-loop core never imports other domains KEPT
Contracts: 13 kept, 0 broken.

$ .venv/bin/ruff check bawan/portfolio/data.py tests/portfolio/test_data.py
All checks passed!
$ .venv/bin/ruff format --check bawan/portfolio/data.py tests/portfolio/test_data.py
2 files already formatted
```

Full portfolio suite: **516 passed** (511 pre-existing + 5 new), 0 failures.

## 4. Files changed

| File | Change |
|---|---|
| `bawan/portfolio/data.py` | +163/−2 (6 functions appended; imports extended) |
| `tests/portfolio/test_data.py` | +135/−2 (section + 3 helpers + 5 tests; imports extended) |

Committed as `26c4dda` (only these two files; untracked `bawan.db` test artifact left alone).

## 5. Deviations from the brief's verbatim code (all lint- or bug-forced)

1. **Brief test-code bug — `PF_RISK_ALERTS.id` → `PF_RISK_ALERTS.c.id`** (2 sites). The brief's verbatim `select(PF_RISK_ALERTS.id)` raises `AttributeError: 'Table' object has no attribute 'id'` under this repo's SQLAlchemy — `Table` exposes columns via `.c`, as all existing `data.py` code does. Verified in the venv; intent unambiguous, fixed mechanically.
2. **C408 (`dict()` call → literal)** — `data.py` upsert `values` and test `_snapshot` base dict converted to `{...}` literals. Semantically identical.
3. **F811/I001 (shadowed local imports removed)** — the brief's function-local `from bawan.portfolio.data import PF_RISK_ALERTS / PF_RISK_SNAPSHOTS` and `from sqlalchemy import select` re-imported names already available at module top level (tests :14, :29-30). Removed the shadows; kept the brief's function-local imports of the CRUD functions themselves. `ruff format` also auto-inserted blank lines after import blocks and split two >100-char signatures.
4. **data.py import list** — isort ordering per repo convention: constants before classes (`COST_SCALE, SHARES_SCALE, PositionPayload, RiskAlert, RiskAlertRecord, RiskDashboard`). The brief's annotation suggesting `timedelta`/`case`/`func` imports was superseded by the brief's own Python-side ack-reset design (no SQL `CASE`); only `date` was needed.
5. **Commit message** — the plan contains no suggested message for Task 3; crafted one following repo convention (`feat(portfolio): ...`, cf. `5c6ebad`, `8c7eae8`).

## 6. Self-review findings

- **Completeness:** all 6 functions and 5 tests from the brief delivered; behavior covered includes ack-reset-on-escalation, ack-preserved-on-same-severity, missing-id → `None`, all four list filters, `target_key` truncation to 100 chars.
- **Quality:** column access via `.c.` consistent with existing `data.py` style; `_row_to_alert_record` shared by list/ack paths (no duplication); no reverse imports introduced (`data.py` → `types` only) — layers contract intact (13/13 kept).
- **Discipline:** TDD order held (RED confirmed before implementation); diff reviewed line-by-line before commit; only the two task files staged.
- **Noticed, not acted on:** untracked `bawan.db` in repo root (pre-existing test artifact, not ignored by `.gitignore` — worth a follow-up chores commit); dispatch/brief scope conflict (§1) needs orchestrator reconciliation.
