---
id: bawan.macro.analytics.idx-block
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Build an index evidence block
sources:
  - path: bawan/macro/analytics.py
    startLine: 168
    endLine: 180
    digest: sha256:fb2cf4527b9cd935b2dee019ef90a2102aef54ef55152114c7870d07a045d6cc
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

Builds one index's evidence block from a fetched leg: the latest value with indicator name and unit plus month-over-month, year-over-year, and 6-month percentage changes, returning None when the leg has no numeric data.