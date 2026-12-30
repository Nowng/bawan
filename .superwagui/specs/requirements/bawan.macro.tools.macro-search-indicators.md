---
id: bawan.macro.tools.macro-search-indicators
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Search the indicator catalog by keyword
sources:
  - path: bawan/macro/tools.py
    startLine: 217
    endLine: 226
    digest: sha256:b9f557a9428f165dc3b3dc12268b25d5729e7cc33ab47b02a61489e7372ccac9
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

WHEN a caller searches the indicator catalog by keyword, THE INDICATOR SEARCH TOOL SHALL run FTS5 full-text search with a CJK LIKE fallback and return up to limit (default 20) indicator rows with id, source, code, name, unit, frequency, and observation date range.