# Task 6 Report — tools_risk.py three tools + wiring + layers contract

**Status:** COMPLETE — RED → GREEN → verified → committed.
**Branch:** `2026-12-23-portfolio-risk-persistence`
**Base:** `89eb036` (Task 5 GREEN)

## Commits

| Commit | Phase | Contents |
|---|---|---|
| `bfc58fc` | RED | `test(portfolio): add failing tests for risk tools wiring` — tests/portfolio/test_tools.py only (+173/−3) |
| `68b4125` | GREEN | `feat(portfolio): add risk tools (snapshot save, alerts list, ack) with wiring` — bawan/portfolio/tools_risk.py (new, +112) + wiring in tools.py / __init__.py / pyproject.toml (+117/−2 across 4 files) |

## Files changed

- `bawan/portfolio/tools_risk.py` (NEW) — three async tool functions (`portfolio_risk_snapshot_save`, `portfolio_risk_alerts_list`, `portfolio_risk_alert_acknowledge`), own `_service` global + `configure()`/`_require_service()` pair (tools_journal.py pattern), `_READ_ANNOTATIONS` / `_WRITE_ANNOTATIONS`, and `register(registrar)` registering all three with honest annotations.
- `bawan/portfolio/tools.py` — top import += `tools_risk` (parallel to `tools_journal`); `register()` tail now calls `tools_risk.register(registrar)` between the journal-close registration and the `portfolio://my-holdings` resource registration.
- `bawan/portfolio/__init__.py` — wiring: `from . import tools_risk as portfolio_tools_risk` + `portfolio_tools_risk.configure(portfolio)` between the existing `portfolio_tools.configure(...)` and `portfolio_tools.register(registrar)` calls.
- `pyproject.toml` — "Bawan portfolio layers are forward-only" contract, tools layer colon list now `bawan.portfolio.tools : bawan.portfolio.tools_journal : bawan.portfolio.tools_risk` (same-tier siblings; tools must still only reach data via service).
- `tests/portfolio/test_tools.py` — `_EXPECTED_TOOL_NAMES` 22→25 (+3 risk tool names); `test_register_attaches_twenty_two_tools` → `test_register_attaches_twenty_five_tools`; `_READ_ONLY_NAMES` += `portfolio_risk_alerts_list`; StubService += 3 call-record lists (`risk_snapshot_save_calls`, `alert_history_calls`, `acknowledge_risk_alert_calls`), 3 result fields, 3 raise-on hooks, 3 stub methods; module-level helpers `_risk_snapshot_saved()` / `_alert_history_result()` / `_risk_alert_record()`; `stub_risk_service` fixture; 4 behavior tests + 1 annotation test; autouse fixture resets `tools_risk.configure(None)`.

## TDD evidence

**RED** (`pytest tests/portfolio/test_tools.py -q`):

```
E   ImportError: cannot import name 'tools_risk' from 'bawan.portfolio'
    (/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/bawan/portfolio/__init__.py)
```

Collection error — the module under test did not exist yet. Matches the brief's Step 2 expectation (tools not registered / functions absent).

**GREEN** (`pytest tests/portfolio/ -q`):

```
525 passed, 8 deselected in 4.53s
```

Brief's targeted filter (`-k "risk_snapshot or risk_alerts or acknowledge or twenty_five"`): `8 passed, 85 deselected in 0.43s`.

**ruff** (`.venv/bin/ruff`, 0.17.1): `ruff check` → `All checks passed!` on all four touched files (one W292 auto-fixed + one formatter reflow in tools_risk.py before the check).

**lint-imports**: `Contracts: 13 kept, 0 broken.` — including "Bawan portfolio layers are forward-only KEPT" with the new `tools_risk` sibling in the tools layer.

## Deviations from the brief (deliberate, with rationale)

1. **Tests import `tools_risk` directly instead of calling via `tools.` re-export.** The brief's snippets assume a `_configure()` helper and `tools.portfolio_risk_*` access, but the actual test file has no `_configure()` (it uses a `stub_service` fixture) and `tools.py` does not re-export journal function names for tests either — it imports them only for `register()`. Re-exporting the three risk names into `tools.py` solely for tests would trip F401 (unused imports) since `register()` delegates to `tools_risk.register()`. The brief's note explicitly permits this ("測試端從 tools import 或從 tools_risk import — 跟隨檔內既有 journal 工具測試的 import 模式決定"); the existing pattern is a fixture-driven stub + direct module call, which is what the committed tests do (`stub_risk_service` fixture + `tools_risk.portfolio_risk_*`).
2. **StubService.acknowledge_risk_alert parses the alert_id** (`uuid.UUID(alert_id)`, raising `ValueError` on malformed input) instead of returning the stub record unconditionally. The brief's own `test_risk_alert_acknowledge_invalid_uuid` ("not-a-uuid" → error) is unsatisfiable against the brief's non-parsing stub, because the tool layer never validates the id itself (the brief states the service layer's `_uuid.UUID()` raise is the error source). The stub now mirrors the real service's behavior; the success path uses a valid UUIDv4 (`f47ac10b-58cc-4372-a567-0e02b2c3d479`).
3. **`from datetime import date` at module top** instead of the brief's function-local `from datetime import date as _date` — matches tools_journal.py's top-level datetime import convention; identical behavior.
4. **`register(registrar: "ToolRegistrar")` with `TYPE_CHECKING` import** instead of the brief's bare `register` parameter — aligns with tools.py's actual `ToolRegistrar` usage, as the brief itself instructs ("register 參數名對齊既有 registrar 用法").
5. **Error handlers carry `# noqa: BLE001 — any failure becomes {"status":"error"}`** — BLE is not in the ruff select list, but this matches the existing tools.py:414 convention verbatim.

## Task 5 review notes — disposition

- **N3 (ack not portfolio-scoped at service layer):** the tool layer adds no additional scoping beyond passing `portfolio_name="default"` through to `acknowledge_risk_alert`, which locks the caller's portfolio row inside the service (`lock_portfolio(session, user_id, portfolio_name)`). Unchanged from Task 5's accepted mitigation (UUIDv4 unguessability). Flagged here for reviewer awareness; no code change made.
- **ValueError from `_uuid.UUID(alert_id)`:** confirmed the tool layer catches it — the broad `except Exception` in `portfolio_risk_alert_acknowledge` converts it to `{"status": "error", "error": str(exc)}`, and `test_risk_alert_acknowledge_invalid_uuid` covers it.

## Remaining

- `bawan.db` (untracked runtime artifact) intentionally not committed.
- Task 7 (full regression) is the next step in the plan.