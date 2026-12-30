---
id: bawan.macro.sync.store-series
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Store parsed series as indicator and observation rows
sources:
  - path: bawan/macro/sync.py
    startLine: 113
    endLine: 135
    digest: sha256:7e95ebd5b46963b935eb502a85073693bc5e9f765290ce42d3cfff9da98c145f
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

WHEN parsed series are persisted, THE MACRO SYNC SHALL upsert each indicator with its observation date range, insert every observation with raw and parsed value, and RETURN the observation row count; an unparseable value raises ParseError unless lenient mode is enabled, in which case it is stored as null.