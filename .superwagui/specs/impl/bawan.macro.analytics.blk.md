---
id: bawan.macro.analytics.blk
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Wrap a sentiment series in a block
sources:
  - path: bawan/macro/analytics.py
    startLine: 623
    endLine: 626
    digest: sha256:b09813a334ba3aaf7707fa1a264f790aa572bd3baa9414282d2ab85802a2ff47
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

Wraps a sentiment series in a {label, date, value} block carrying any extra keyword fields, returning None when the series is empty.