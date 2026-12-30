# Task 2 Report — data.py 兩張新表 (pf_risk_snapshots / pf_risk_alerts)

**Status:** DONE_WITH_CONCERNS (minor, documented deviations from brief code — see Self-review)
**Branch:** 2026-12-23-portfolio-risk-persistence
**BASE:** `6af838167830d8aa12643cdd60f71eee1b355c06`
**HEAD:** `5c6ebadea14d3b3ba82577ed246b55eca11d4201`
**Commit:** `feat(portfolio): add pf_risk_snapshots and pf_risk_alerts tables` (2 files changed, 92 insertions, 2 deletions)

## What was done

Added two SQLAlchemy Core table definitions to `bawan/portfolio/data.py` (after `PF_POSITIONS`), plus their schema tests in `tests/portfolio/test_data.py`, following the brief's exact code as contract:

- `PF_RISK_SNAPSHOTS` (`pf_risk_snapshots`): append-only snapshot table — `id` (Uuid PK, default uuid4), `portfolio_id` (Uuid FK → pf_portfolios.id ON DELETE CASCADE, indexed), `captured_at` (DateTime(timezone=True), indexed), `total_value` Numeric(20,4), `max_sector_pct` Numeric(8,4), `portfolio_var_95` / `portfolio_var_99` / `total_pnl` Numeric(20,4), `position_count` Integer, `sector_concentration` JSON. All columns nullable=False.
- `PF_RISK_ALERTS` (`pf_risk_alerts`): daily-upsert + ack workflow table — `id`, `portfolio_id` (FK CASCADE, indexed), `alert_type` String(50), `target_key` String(100) server_default="portfolio", `alert_date` Date, `severity` String(20), `message` Text, `details` JSON, `created_at` / `updated_at` DateTime(timezone=True), `acknowledged_at` DateTime(timezone=True) nullable, `acknowledged_by` String(100) nullable, and `UniqueConstraint("portfolio_id", "alert_type", "target_key", "alert_date", name="uq_pf_risk_alerts_daily")`.
- Imports: added `Date`, `Integer`, `JSON` to the sqlalchemy import list in data.py (`uuid` was already imported — PF_PORTFOLIOS uses `default=uuid.uuid4`).
- Tests: 3 new tests in `tests/portfolio/test_data.py` (`test_risk_tables_registered`, `test_pf_risk_alerts_unique_constraint`, `test_pf_risk_snapshots_columns`), using the existing `factory` fixture (returns `sessionmaker(bind=engine)`, so `factory.kw["bind"]` exposes the engine exactly as the brief assumed — no fixture adaptation needed).

No CRUD helpers, no service, no tools changes — those are Tasks 3–6 (no scope creep). `bawan.db` (pre-existing untracked file, not created by this task) was left unstaged.

## TDD evidence

### RED — `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q -k risk` (before implementation)

```
==================================== ERRORS ====================================
________________ ERROR collecting tests/portfolio/test_data.py _________________
ImportError while importing test module '/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/tests/portfolio/test_data.py'.
Hint: make sure your test modules/packages have valid Python names.
Traceback:
../../../.local/share/uv/python/cpython-3.13.14-linux-x86_64-gnu/lib/python3.13/importlib/__init__.py:88: in import_module
    return _bootstrap._gcd_import(name[level:], package, level)
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
tests/portfolio/test_data.py:25: in <module>
    from bawan.portfolio.data import (  # noqa: F401
E   ImportError: cannot import name 'PF_RISK_ALERTS' from 'bawan.portfolio.data' (/mnt/md0/raid0_home/sensei/works/stock/bawan-mcp/bawan/portfolio/data.py)
=========================== short test summary info ============================
ERROR tests/portfolio/test_data.py
!!!!!!!!!!!!!!!!!!!! Interrupted: 1 error during collection !!!!!!!!!!!!!!!!!!!!
1 error in 0.08s
```

Matches the brief's expected RED (ImportError; the first missing name hit is `PF_RISK_ALERTS` — same root cause as the anticipated `PF_RISK_SNAPSHOTS` ImportError, since both are imported on the same line).

### GREEN — same command (after implementation, post-ruff-format)

```
...                                                                      [100%]
3 passed, 31 deselected in 0.04s
```

Full touched file: `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio/test_data.py -q` → `34 passed in 0.15s` (31 pre-existing + 3 new).
Full portfolio suite (extra safety): `PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio -q` → `511 passed, 8 deselected in 4.64s`.

Lint: `.venv/bin/ruff check` on both files → `All checks passed!`; `.venv/bin/ruff format --check` → `2 files already formatted` (both files were format-clean at HEAD before this task, verified via `git show HEAD:<file> | ruff format --check -`).

## Files changed

- `bawan/portfolio/data.py` — +3 sqlalchemy imports (`JSON` placed first in the import block per ruff isort constant-grouping), +`PF_RISK_SNAPSHOTS`, +`PF_RISK_ALERTS`.
- `tests/portfolio/test_data.py` — +`inspect` to sqlalchemy import; +`PF_RISK_ALERTS`, `PF_RISK_SNAPSHOTS` to the data import block; +3 tests under a `# -- risk tables (Task 2)` section.

## Self-review findings

Completeness: all 5 brief steps done; table names, column names, types, scales, FK/CASCADE, indexes, server_default, and constraint name match the brief exactly; test count (3) matches.

Deviations from the brief's literal code (all forced by the actual environment/repo conventions; semantics unchanged):

1. **`u["columns"]` → `u["column_names"]`** in `test_pf_risk_alerts_unique_constraint`. SQLAlchemy 2.1.10's SQLite inspector returns `{'name': ..., 'column_names': [...]}` from `get_unique_constraints` (verified by direct probe); the brief's `u["columns"]` raises `KeyError: 'columns'` and cannot pass. Assertion semantics identical. The brief's own note anticipates adapting test mechanics to the actual environment.
2. **`# noqa: F401`** on the `from bawan.portfolio.data import (` line in the test file. The brief's tests reference tables by string name via the inspector and never use the imported symbols; without the noqa, ruff (F-rules selected; per-file-ignores for tests cover only F403/F405) fails with unused-import errors. The import is kept exactly as the brief wrote it (it is what produces the RED ImportError).
3. **Import ordering/formatting**: `JSON` moved to the top of data.py's sqlalchemy import block (ruff isort `order-by-type`: ALL-CAPS constants precede CamelCase classes), and `ruff format` exploded the `UniqueConstraint(...)` args one-per-line and the `expected = {...}` set literal one-per-element (magic trailing comma). Both are the repo's enforced formatting; no semantic change.

Quality/hygiene: matches existing file conventions (Table style mirrors PF_POSITIONS incl. wrapped FK column; section-header comment style in tests mirrors existing sections). Discipline: only the two files named in the brief were touched.

## Concerns

- None blocking. The three deviations above are the only places where the brief's literal snippet could not be copied verbatim; each was forced by the pinned SQLAlchemy 2.1.10 API / repo ruff config, and each is the minimal change preserving the brief's assertion semantics.
- Note for Task 3: the unique constraint `uq_pf_risk_alerts_daily` is verified at schema level here; upsert/ack behavior tests come with the CRUD helpers.