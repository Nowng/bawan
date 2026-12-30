---
id: bawan.macro.parsers.securities.col-cost
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Penalize value against its column median
sources:
  - path: bawan/macro/parsers/securities.py
    startLine: 72
    endLine: 78
    digest: sha256:75e058f5df2fb38bf0a1168ba8a02d57f2b84ea53b57561a5b17af02012a6453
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

Returns the log-deviation penalty of a candidate value against its column median when median-based scoring is active, and 0.0 otherwise.