---
id: bawan.macro.tools.macro-get-series
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch cached observations for one indicator
sources:
  - path: bawan/macro/tools.py
    startLine: 234
    endLine: 254
    digest: sha256:33ad13c7bf6af0d9c618b3e3030f943800fbdaaa066fabaeab1613d3cbd84d3f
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

WHEN a caller requests observations for one indicator, THE SERIES TOOL SHALL return cached observation rows within the optional inclusive YYYY-MM-DD date bounds, applying dimension filters (Table1–Table4) and the row limit (default 1000), and return an empty list when the indicator is missing or the supplied dimensions match none.