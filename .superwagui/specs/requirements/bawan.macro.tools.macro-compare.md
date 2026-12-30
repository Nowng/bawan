---
id: bawan.macro.tools.macro-compare
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Compare multiple series on a common date axis
sources:
  - path: bawan/macro/tools.py
    startLine: 267
    endLine: 277
    digest: sha256:e6bad41a2701bec803ff7ed1b80347499a087eb1db4aac64222ab0833ba7f0d5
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

WHEN a caller compares multiple series, THE SERIES COMPARE TOOL SHALL date-align the requested series into columns keyed source:code (with dimension suffixes when given), return rows sorted by date ending with a _columns marker row, and return an empty list when no series resolves.