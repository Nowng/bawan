---
id: bawan.macro.parsers.securities.dp
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.8
title: Memoized DP over row field partitions
sources:
  - path: bawan/macro/parsers/securities.py
    startLine: 61
    endLine: 101
    digest: sha256:10855f7e19f2bb4b72058007e037e9c0c368dc7eadaac58f92193bcbbfe2b6f7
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

Memoized dynamic-programming helper returning the (cost, values-tuple) for partitioning fields from index i into k remaining columns, or None when impossible; trailing empty fields are allowed to satisfy the remaining columns at zero cost.