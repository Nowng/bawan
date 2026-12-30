---
id: bawan.macro.tools.macro-export-momentum
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report export/import momentum from customs data
sources:
  - path: bawan/macro/tools.py
    startLine: 310
    endLine: 315
    digest: sha256:4d6884f57ce856597711aae6394166b3ba53adba65596a6d99b5779de4845c15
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

WHEN a caller requests export momentum, THE EXPORT MOMENTUM TOOL SHALL return customs-based year-over-year, 3-month rolling year-over-year, record-high, and trend flags for exports, imports, and trade balance as structured evidence with signals, not investment advice.