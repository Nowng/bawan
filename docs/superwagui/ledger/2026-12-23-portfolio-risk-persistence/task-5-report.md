# Task 5 Report — service.py three orchestration methods

**Status:** COMPLETE — RED → GREEN → verified → committed.
**Branch:** `2026-12-23-portfolio-risk-persistence`
**Base:** `26c4dda` (Task 3 CRUD helpers)

## Commits

| Commit | Phase | Contents |
|---|---|---|
| `ec9210b` | RED | `test(portfolio): add failing tests for risk snapshot save, history, and ack` — tests/portfolio/test_service.py only (+146/−2) |
| `89eb036` | GREEN | `feat(portfolio): add risk snapshot save, alert history, and ack service methods` — bawan/portfolio/service.py (+85) and ruff-format touch-ups to the test file |

## Files changed

- `bawan/portfolio/service.py` — data import block += `acknowledge_alert`, `get_or_create_portfolio`, `insert_risk_snapshot`, `list_alert_history`, `upsert_risk_alerts`; types import block += `AlertHistoryResult`, `RiskAlertRecord`, `RiskSnapshotSaved`; three new methods appended after `get_risk_alerts` (end of file): `save_risk_snapshot`, `get_alert_history`, `acknowledge_risk_alert`.
- `tests/portfolio/test_service.py` — new section "risk persistence" between the risk-alerts and watchlists sections: `_risk_service` helper + 4 tests; module-top imports extended (`timedelta`, `ensure_schema`, `METADATA`/`PF_RISK_ALERTS`/`PF_RISK_SNAPSHOTS`, `AlertHistoryResult`, `select`).

## TDD evidence

**RED** (`pytest tests/portfolio/test_service.py -q -k "risk_snapshot or alert_history or acknowledge_risk"`):

```
E       AttributeError: 'PortfolioService' object has no attribute 'save_risk_snapshot'
tests/portfolio/test_service.py:1186: AttributeError
=========================== short test summary info ============================
FAILED tests/portfolio/test_service.py::test_save_risk_snapshot_persists_row
FAILED tests/portfolio/test_service.py::test_save_risk_snapshot_appends_but_alerts_dedupe
FAILED tests/portfolio/test_service.py::test_get_alert_history_via_service - ...
FAILED tests/portfolio/test_service.py::test_acknowledge_risk_alert_via_service
4 failed, 79 deselected in 0.17s
```

Matches the brief's Step 2 expectation (AttributeError, method absent).

**GREEN** (after implementing, `pytest tests/portfolio/ -q`):

```
520 passed, 8 deselected in 4.96s
```

**Gates:**

- `.venv/bin/ruff check bawan/portfolio/service.py tests/portfolio/test_service.py` → `All checks passed!`
- `.venv/bin/ruff format --check` (same files) → `2 files already formatted`
- `PATH="$PWD/.venv/bin:$PATH" .venv/bin/lint-imports` → `Contracts: 13 kept, 0 broken.` (service.py imports only data.py/types.py/config/ledger/service_risk — no tools import; forward-only layers intact)

## Deviations from brief (with rationale)

1. **Brief bug fixed (known-pattern):** the skeleton's `add_position(..., average_cost_basis=Decimal("100"))` does not exist — the actual 5th parameter is `price` (`bawan/portfolio/service.py:160`). All tests use `price=Decimal("100")`. Same class of bug as Task 3's `.id` vs `.c.id`; fixed rather than copied.
2. **Fixture as helper, not inline ×4:** the brief's Step 1 code block is explicitly "骨架与斷言方向" with the full body delegated to the implementer per existing fixture patterns. Added `_risk_service(tmp_path, market_data=None)` (risk.db → `create_engine_from_settings` → `ensure_schema(engine, METADATA)` → `PortfolioService`), mirroring the existing `_service` / `_seeded_correlation_service` precedent. Test 1 keeps the brief's fixture semantics and assertions verbatim.
3. **Sectors seeded in tests 2–4:** `StubMarketData(quotes={"AAPL": 150.0}, sectors={"AAPL": "Technology"})`. Rationale: the brief's history skeleton filters `alert_type="concentration"`; without a sector the single-position portfolio produces only a sizing alert (concentration is skipped for the "Unknown" bucket). With Technology at 100% > 50% default, each save produces exactly 2 alerts (concentration/critical + sizing/warning; no drawdown — 1500 value vs 1000 cost is profit). Test 1 follows the brief exactly (quotes only, 1 snapshot row asserted — alert count not asserted there).
4. **Two commits instead of the brief's single Step-5 commit:** the dispatch mandates commit-as-RED then commit-as-GREEN; the brief's `git add` of both files was written for a single end-of-task commit. RED commit contains tests only; GREEN commit contains the implementation (+ format-only test touch-ups).
5. **Imports hoisted to module top:** the brief shows inline imports inside the test body; the file's dominant convention is module-top imports (one inline precedent at old line 819). Hoisting avoids 4× duplication and keeps ruff-isort clean. One inline `import uuid` remains inside test 4 (used once).
6. **Cosmetic:** `ruff format` collapsed the brief's 3-line `save_risk_snapshot` signature to one line (96 chars ≤ 100 limit) and two test call sites; no semantic change. The implementation methods otherwise follow the brief's Step 3 code verbatim, including `import uuid as _uuid` inside `acknowledge_risk_alert._write`.

## Self-review notes

- **Dedup determinism:** first save → `alerts_upserted=2, alerts_deduped=0`; second same-day save → `alerts_upserted=0, alerts_deduped=2` (`2 >= 2` satisfies the brief's `>=` direction). `PF_RISK_SNAPSHOTS` is append-only → 2 rows; `PF_RISK_ALERTS` unique per `(portfolio_id, alert_type, target_key, alert_date)` → 2 rows. Verified by test 2 against real SQLite, not mocks.
- **Threshold env-dependence:** alert thresholds come from `_env_float` env overrides with defaults (sector warn 0.30 / critical 0.50, position warn 0.20, loss warn 0.10). Existing risk tests already depend on these defaults; consistent with suite conventions.
- **Invalid UUID:** `_uuid.UUID(alert_id)` raises `ValueError` — intentionally uncaught at the service layer per the brief (Task 6 tool layer catches). Not tested here (out of scope).
- **Naming collision avoided:** service methods `save_risk_snapshot` / `get_alert_history` / `acknowledge_risk_alert` vs data functions `insert_risk_snapshot` / `list_alert_history` / `acknowledge_alert` — no recursion; `lock_portfolio` / `get_or_create_portfolio` reused from existing imports.
- **Session pattern:** writes use `session_scope(self._session_factory, sqlite_immediate=True)` (same as `add_position`); reads use `read_only_session_scope`; blocking DB work wrapped in `asyncio.to_thread`, matching the file's existing orchestration style.
- **Untracked `bawan.db`** in repo root left untouched (pre-existing, not part of this task; not staged in either commit).