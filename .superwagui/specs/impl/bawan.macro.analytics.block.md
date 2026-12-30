---
id: bawan.macro.analytics.block
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: Wrap a valuation series in a block
sources:
  - path: bawan/macro/analytics.py
    startLine: 521
    endLine: 525
    digest: sha256:41591570ba427f0f8fee2489415ffca8f3ad0af3174f63c97f3472eb4801471d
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

Wraps a valuation series in a {label, date, value} block carrying any extra keyword fields, returning None when the series is empty.