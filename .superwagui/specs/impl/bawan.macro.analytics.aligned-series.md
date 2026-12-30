---
id: bawan.macro.analytics.aligned-series
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Align two series on common dates
sources:
  - path: bawan/macro/analytics.py
    startLine: 785
    endLine: 790
    digest: sha256:27480622b58c1cfd64009816ef0e4827bacf02307765f9f95b6d6257e371f9da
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

Aligns two (date, value) series on their common dates, applying the supplied combine function to each pair.