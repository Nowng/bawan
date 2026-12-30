---
id: bawan.screening.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Screening Tools
sources:
  - path: bawan/screening/tools.py
    startLine: 93
    endLine: 99
    digest: sha256:c1457333b57c866fa91c5660f59274d0054e6b8aa89ae0a6e061787d4914c0d7
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 73
    endLine: 79
    digest: sha256:dd20648c74786f59550069365346231e3947f16e213c4e3ee2344b6c6f08d881
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 63
    endLine: 69
    digest: sha256:322dec27593ddd0dd406a16ca793528d97ad11c965895fb5bea3984522e1c907
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 103
    endLine: 119
    digest: sha256:5976ff016955b9dd3b1938cf9f394de1395590cb8efea7eae2d007d6b501a2d1
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 83
    endLine: 89
    digest: sha256:73df0af6306a69552079ad0330f59e451c4b74e7b21046b622f187fcff5ee731
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 150
    endLine: 171
    digest: sha256:71746bcfde01301057e7c35e1dd72fb3ed1ec0defbbea5196115f331b6b29cbf
    certainty: static
  - path: bawan/screening/tools.py
    startLine: 123
    endLine: 146
    digest: sha256:06cb94452619480aec302e568dd68921f3253876b77b839d98bf61417adee2e5
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN screening_get_all is called, THE SCREENING TOOL SHALL delegate to service.get_all, dump the model, add "status": "success", and return it — the latest snapshot of each screen, each independently dated; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bearish is called, THE SCREENING TOOL SHALL delegate to service.get_bearish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_bullish is called, THE SCREENING TOOL SHALL delegate to service.get_bullish with limit (default 20) and optional min_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_by_criteria is called, THE SCREENING TOOL SHALL build a ScreeningCriteria from the optional min_momentum_score, min_volume, max_price, and min_combined_score arguments (AND-ed), delegate to service.get_by_criteria with limit (default 20), and return the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN screening_get_supply_demand is called, THE SCREENING TOOL SHALL delegate to service.get_supply_demand with limit (default 20) and optional min_momentum_score, returning the success results payload; any exception becomes {"status": "error", "error": str(exc)}; WHEN register is called, THE SCREENING TOOL LAYER SHALL register the five read-only getters with read_only_hint annotations and screening_run_screens with read_only_hint False, destructive_hint False, idempotent_hint True; WHEN screening_run_screens is called, THE SCREENING TOOL SHALL recompute the named screen (validity checked at runtime by service.run_screen's ValueError) or all three when screen is omitted, always returning a screen-name -> ScreenRun mapping so callers never branch on shape. WHEN every run screened zero symbols, THE SCREENING TOOL SHALL return the error payload explaining the local universe is empty and pointing to the price-history fetch tools. Other exceptions become {"status": "error", "error": str(exc)}.

Derives from maverick.screening.tools.get-all, maverick.screening.tools.get-bearish, maverick.screening.tools.get-bullish, maverick.screening.tools.get-by-criteria, maverick.screening.tools.get-supply-demand, maverick.screening.tools.register, maverick.screening.tools.run-screens