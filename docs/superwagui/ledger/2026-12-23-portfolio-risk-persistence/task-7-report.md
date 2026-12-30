# Task 7 Report — Full regression + contract validation

**Status:** COMPLETE — implementation validated end-to-end; 1 regression found, fixed, re-verified green; committed.
**Branch:** `2026-12-23-portfolio-risk-persistence`
**Base:** `68b4125` (Task 6 GREEN)
**Final commit:** `9ae04ce` — `chore(portfolio): risk persistence regression fixes`

## Gate evidence (all runs fresh on this task, in order)

### Gate 1 — ruff (brief Step 1)

```
.venv/bin/ruff check bawan tests        → All checks passed!   (exit 0)
.venv/bin/ruff format --check bawan/portfolio/data.py bawan/portfolio/service.py \
    bawan/portfolio/tools_risk.py bawan/portfolio/types.py
                                        → 4 files already formatted   (exit 0)
```

No format drift found → no `.venv/bin/ruff format` run needed. After the regression fix (Gate 4), the changed file was re-verified: `ruff check tests/macro/test_tools_registration.py` → All checks passed; `ruff format --check` → 1 file already formatted.

### Gate 2 — importlinter contracts (brief Step 2)

```
PATH="$PWD/.venv/bin:$PATH" .venv/bin/lint-imports
→ Analyzed 316 files, 1033 dependencies.
→ Contracts: 13 kept, 0 broken.   (exit 0)
```

Both portfolio contracts explicitly KEPT:
- `Bawan portfolio layers are forward-only KEPT`
- `Bawan portfolio core never imports other domains KEPT`

(All 13: Technical layers, backtest layers/core/service-and-tools, portfolio layers/core, screening layers/core, Research layers/core/service-and-tools, Research-loop layers/core.)

### Gate 3 — portfolio + contract domain tests (brief Step 3)

```
PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests/portfolio tests/contract -q
→ 1459 passed, 8 deselected in 140.28s   (0 failed)
```

This confirms all Task 1–6 implementations are intact (types, data tables/helpers, service methods, tools + wiring — the full 525-test portfolio suite plus contract tests all green).

### Gate 4 — full suite, non-integration (brief Step 4)

**First run — 1 failure found:**

```
PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests -q -m "not integration"
→ FAILED tests/macro/test_tools_registration.py::test_all_fifteen_macro_tools_registered
→ 1 failed, 3439 passed, 221 deselected, 1 xfailed in 214.13s
```

**Diagnosis:** the test asserts a hardcoded *global* registered-tool count of 261. This branch's Task 6 wiring (`tools.py` → `tools_risk.register(registrar)`) legitimately added 3 tools — `portfolio_risk_snapshot_save`, `portfolio_risk_alerts_list`, `portfolio_risk_alert_acknowledge` — bringing the total to 264. Evidence it is a stale-expectation regression from this branch, not a pre-existing failure:

- `MACRO_TOOLS <= registered` assertion passed — all 15 macro tools present; only the count assert failed (`assert 264 == 261`).
- `git log 238f53b..HEAD -- tests/macro/test_tools_registration.py` → empty: the test was untouched on this branch.
- `git diff 238f53b..HEAD -- bawan/portfolio/tools.py` → the only registration change on the branch is the `tools_risk.register(registrar)` call (+3 tools). 261 + 3 = 264 = observed.
- The count comment documents the same update-per-tool-addition convention historically ("+4 research_loop (rtk B1) + 1 export_signals (rtk B2)").
- Other hardcoded counts in the suite are domain-scoped (`tests/research/test_tools_availability.py` == 3, `tests/backtest/test_tools_availability.py` == 14) and unaffected by portfolio tools.

Task 6 did not catch this because its validation was portfolio-scoped (`tests/portfolio/`); the global count lives in `tests/macro/`.

**Fix (brief authorizes: "若有問題修到綠為止"):** `tests/macro/test_tools_registration.py` — expected count 261 → 264, comment extended with `+ 3 portfolio risk persistence (snapshot save / alerts list / ack)`. Committed as `9ae04ce`.

**Re-run after fix — green:**

```
.venv/bin/ruff check tests/macro/test_tools_registration.py   → All checks passed!
PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests -q -m "not integration"
→ 3440 passed, 221 deselected, 1 xfailed, 1969 warnings in 214.66s   (0 failed)
```

Collection consistency check: 3440 + 221 + 1 = 3662 collected, matching the integration run's 212 + 8 + 3441 + 1 = 3662 — no tests lost or silently skipped between the two marker filters.

Brief baseline note: brief estimated "3413 passed + 本次新增(約 +15)". Actual non-integration passed = 3440 (+27 over the quoted 3413 figure; the brief's baseline was approximate and predated the final Task 5/6 test additions). Zero failures is the gate; the delta is additive tests from Tasks 1–6, not regressions.

### Gate 5 — integration suite (brief Step 5, optional)

```
PATH="$PWD/.venv/bin:$PATH" .venv/bin/pytest tests -q -m integration
→ 212 passed, 8 skipped, 3441 deselected, 1 xfailed in 170.42s
```

Exact match to the brief's baseline (212 passed / 8 skipped). Environment allowed the run.

### Gate 6 — commit (brief Step 6)

```
git add tests/macro/test_tools_registration.py
git commit -m "chore(portfolio): risk persistence regression fixes"
→ [2026-12-23-portfolio-risk-persistence 9ae04ce] 1 file changed, 2 insertions(+), 2 deletions(-)
```

**Deviation from brief:** the brief's step 6 says `git add -A`, but that would stage the untracked `bawan.db` runtime artifact, which Task 6's report explicitly records as "intentionally not committed". Only the fixed test file was staged. Post-commit `git status --short` → `?? bawan.db` only (clean otherwise).

## Regressions found

**1 regression, fixed:** `tests/macro/test_tools_registration.py::test_all_fifteen_macro_tools_registered` — stale hardcoded global tool count (261) after this branch added 3 portfolio risk tools (264 actual). Root cause: Task 6 validation was portfolio-scoped and did not run the macro domain's global-count test. Fixed by updating the expected count + convention comment; re-verified green (Gate 4 re-run, Gate 5).

**No other regressions:** full non-integration suite (3440 tests across all domains — portfolio, macro, backtest, screening, research, research-loop, derivatives, scheduler, market_data, unit, contract) passes with 0 failures; integration suite matches baseline exactly; lint-imports 13/13.

The 1969 warnings are pre-existing third-party/future-behavior warnings (SQLAlchemy SAWarning on sqlite URI args in `bawan/platform/db.py:293`, Pandas4Warning on `infer_freq` in `bawan/platform/serde.py`, urllib3 InsecureRequestWarning in integration runs) — unrelated to this plan's changes and present before it.

## Final verdict

**Implementation complete and validated.** The portfolio-risk-persistence feature (Tasks 1–6: 3 Pydantic models, 2 tables + 5 data helpers, 3 service methods, 3 MCP tools + wiring) works end-to-end:

- Full non-integration suite: **3440 passed, 0 failed**
- Integration suite: **212 passed, 8 skipped** (baseline match)
- Portfolio + contract domains: **1459 passed, 0 failed**
- import-linter: **13 contracts kept, 0 broken** (incl. both portfolio contracts)
- ruff check + format: **clean**
- The single regression found (macro global tool count) is fixed and re-verified at commit `9ae04ce`.

The branch is green and ready for merge/integration per the plan's completion criteria.