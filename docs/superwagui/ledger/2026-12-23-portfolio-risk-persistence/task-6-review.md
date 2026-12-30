# Task 6 Review — portfolio_risk MCP tools (wiring + tools_risk.py)

- **Branch:** 2026-12-23-portfolio-risk-persistence
- **Range reviewed:** 89eb036 (Task 5 GREEN) → bfc58fc (RED, tests only) → 68b4125 (GREEN, tools_risk.py + wiring)
- **Reviewed:** 2026-12-23, read-only reviewer session (no source files modified)

## Verdict: **APPROVED_WITH_NOTES**

All 8 checklist items pass. The implementation is correct, complete, layer-compliant, and matches the brief's conventions (tools_journal pattern). Five worker-declared deviations were checked against the brief and the codebase — all acceptable (2 brief-permitted, 1 bug-forced, 2 convention-aligned). Three non-blocking notes are recorded below (N3 carry-forward, limit passthrough, stale 500-line-cap docstring).

---

## 1. Completeness — PASS

- **3 tool functions present** in `bawan/portfolio/tools_risk.py` (new, 112 lines):
  - `portfolio_risk_snapshot_save(portfolio_name="default")` → `service.save_risk_snapshot("default", portfolio_name)`
  - `portfolio_risk_alerts_list(unacked_only=False, date_from=None, date_to=None, alert_type=None, severity=None, limit=50, portfolio_name="default")`
  - `portfolio_risk_alert_acknowledge(alert_id, acknowledged_by="agent", portfolio_name="default")`
- **Wiring:** `bawan/portfolio/tools.py:13` imports `tools_risk`; `register()` (tools.py:460) calls `tools_risk.register(registrar)` before resource registration. `bawan/portfolio/__init__.py` `register_tools()` calls `portfolio_tools_risk.configure(portfolio)` before `portfolio_tools.register(registrar)`.
- **Layers contract:** `pyproject.toml:119` first layer now `"bawan.portfolio.tools : bawan.portfolio.tools_journal : bawan.portfolio.tools_risk"`.
- **Tests:** 4 behavior tests + 1 annotation test present (see §5).

## 2. Correctness — PASS

- **Service call signatures match** (`bawan/portfolio/service.py`):
  - `save_risk_snapshot(user_id, portfolio_name)` (:469) ← tool passes `("default", portfolio_name)` ✓
  - `get_alert_history(user_id, portfolio_name, alert_type, severity, date_from, date_to, unacked_only, limit)` (:500) ← all kwargs forwarded ✓
  - `acknowledge_risk_alert(user_id, portfolio_name, alert_id, acknowledged_by)` (:531) ← positional order matches ✓
- **Error handling:** all three bodies wrapped in `try/except Exception  # noqa: BLE001` → `{"status": "error", "error": str(exc)}`; `_require_service()` RuntimeError lands in the same handler. `date.fromisoformat` ValueError (malformed `date_from`/`date_to`) is caught at the tool layer as the brief specified.
- **UUID validation:** the tool layer does NOT pre-validate `alert_id`; the service's `_uuid.UUID(alert_id)` (service.py:542) raises ValueError inside the write session, propagates out, and is caught by the tool's except. Test `test_risk_alert_acknowledge_invalid_uuid` ("not-a-uuid" → `status == "error"`) covers it. Consistent with the Task 5 disposition.
- **None-record handling:** `acknowledge` returns `{"status": "error", "error": f"alert {alert_id} not found"}` when the service returns None (data.py:448-449 returns None when rowcount == 0). ✓
- **Annotations:** save/ack use `_WRITE_ANNOTATIONS` (`read_only_hint: False`), list uses `_READ_ANNOTATIONS` (`read_only_hint: True`) — semantically correct (save/ack mutate, list reads).

## 3. Wiring — PASS

- `tools.py` `register()` attaches `tools_risk.register(registrar)` alongside `optimizer.register` / `tools_journal.register`. ✓
- `__init__.py` `configure(portfolio)` called for `tools_risk` in the same block as `tools.configure(...)` / `tools_journal.configure(...)`. ✓
- Autouse fixture `_reset_service_globals` in `tests/portfolio/test_tools.py` resets `tools_risk.configure(None)` (with `# ty: ignore[invalid-argument-type]  # D6`), matching the existing `tools.configure(None)` reset convention. ✓

## 4. Layers — PASS

- `tools_risk.py` imports only `bawan.portfolio.service` (plus stdlib `datetime`, `typing`). No direct `bawan.portfolio.data` import. ✓
- Forward-only contract intact; `lint-imports` reports **"Contracts: 13 kept, 0 broken"** including "Bawan portfolio layers are forward-only KEPT". ✓

## 5. Tests — PASS

- `_EXPECTED_TOOL_NAMES` extended to **25** (counted programmatically from the set literal). ✓
- Renamed `test_register_attaches_twenty_two_tools` → `test_register_attaches_twenty_five_tools`. ✓
- `_READ_ONLY_NAMES` += `portfolio_risk_alerts_list`. ✓
- `StubService`: +3 call lists (`risk_snapshot_calls`, `alert_history_calls`, `acknowledge_risk_alert_calls`), +3 result fields, +3 raise-on hooks, +3 stub methods. ✓
- 4 behavior tests: snapshot success (asserts `calls == [("default", "default")]`), alerts_list (`unacked_only=True`, `limit=10` forwarded), ack success (valid UUID `f47ac10b-58cc-4372-a567-0e02b2c3d479`), ack invalid UUID ("not-a-uuid" → error). ✓
- Annotation test asserts save `read_only_hint` False, list True, ack False. ✓
- Module helpers `_risk_snapshot_saved()` / `_risk_alert_record()` / `_alert_history_result()` + `stub_risk_service` fixture. ✓

## 6. Deviations — all 5 acceptable

1. **Tests import `tools_risk` directly** — *brief-permitted*: brief says tests may import from `tools` or `tools_risk`, following the existing journal pattern; confirmed at `tests/portfolio/test_tools.py:1650` (`from bawan.portfolio.tools_journal import portfolio_journal_add_trade`). Re-exporting through `tools.py` would trip ruff F401 (unused imports).
2. **StubService parses `uuid.UUID(alert_id)`** — *bug-forced*: the brief's invalid-UUID test is unsatisfiable against the brief's own non-parsing stub, because the tool layer never validates the id — the error source is the service's `_uuid.UUID()`. The stub must mirror the real service to exercise the error path. Correct fix.
3. **Top-level `from datetime import date`** — *convention-aligned*: `tools_journal.py` imports `datetime` at module top level. Behavior identical.
4. **TYPE_CHECKING `ToolRegistrar`** — *convention-aligned*: `tools.py:460` uses `def register(registrar: "ToolRegistrar")` with a TYPE_CHECKING import; `tools_risk.py:104` matches, as the brief's "align with existing registrar usage" requires.
5. **`# noqa: BLE001` on `except Exception`** — *convention-aligned*: verbatim match with `tools.py:414` (`except Exception as exc:  # noqa: BLE001 — any failure becomes {"status":"error"}`).

## 7. Independent evidence (re-run by reviewer)

| Check | Command | Result |
|---|---|---|
| Portfolio suite | `.venv/bin/pytest tests/portfolio/ -q` | **525 passed, 8 deselected** (4.42s) — matches expected |
| Risk-filtered | `pytest tests/portfolio/test_tools.py -k "risk_snapshot or risk_alerts or acknowledge or twenty_five or risk_tools" -q` | 9 passed |
| Lint | `.venv/bin/ruff check` on the 4 touched Python files | All checks passed |
| Layers | `.venv/bin/lint-imports` | 13 contracts kept, 0 broken |
| RED validity | `git show 89eb036:bawan/portfolio/tools_risk.py` | path not in base → RED tests fail with ImportError at collection, matching report evidence |

## 8. Review package & scope — PASS

- `review-89eb036..68b4125.diff` is **byte-identical** to `git diff 89eb036..68b4125` (verified with `diff`).
- Commit split matches report: bfc58fc = `tests/portfolio/test_tools.py` only (+173/−3); 68b4125 = `bawan/portfolio/__init__.py` (+2), `bawan/portfolio/tools.py` (+3/−1), `bawan/portfolio/tools_risk.py` (new, +112), `pyproject.toml` (+2/−1).
- **No scope creep**: exactly 5 files across both commits, all brief-scoped.
- `bawan.db` is untracked and **not staged**. ✓

## Notes (non-blocking)

1. **N3 carry-forward (ack not portfolio-scoped) — confirmed unchanged, disposition stands.** `data.py:439-455` `acknowledge_alert` UPDATEs `PF_RISK_ALERTS` by `id` only; the service's `lock_portfolio` (data.py:197-206) serializes within the caller's portfolio but does not scope the UPDATE. A caller who obtains another portfolio's alert UUID (UUIDv4, unguessable) could acknowledge it. Mitigation accepted at Task 5; no *additional* scoping gaps found — `list_alert_history` (data.py:424) and `save_risk_snapshot` are both portfolio-scoped. Minor side observation (pre-existing Task 3/5 design, not introduced here): `lock_portfolio` → `get_or_create_portfolio` would create an empty portfolio row as a side effect when acknowledging a nonexistent alert.
2. **`limit` passthrough (minor, consistent with codebase):** the tool forwards `limit` unvalidated to SQL `.limit(limit)` (data.py:435). No clamping precedent exists in `tools.py` either, so this is convention-consistent; a future hardening could clamp it at the tool layer.
3. **Stale 500-line-cap reference (pre-existing):** `tools_journal.py`'s docstring cites a 500-line-per-file cap enforced by `tests/structure/test_harness_rules.py`, but that test/file does not exist in this repo (stale upstream reference; full suite passes). `tools.py` is now 506 lines — not a violation of anything actually enforced here, but worth watching if the cap is ever re-landed.

## Verdict rationale

No blocking issues: all tools correct and layer-compliant, tests genuine (RED proven via missing-module ImportError), evidence independently reproduced, deviations all justified. The three notes are observations, not defects introduced by this task. **APPROVED_WITH_NOTES.**
