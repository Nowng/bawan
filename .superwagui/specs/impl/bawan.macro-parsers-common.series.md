---
id: bawan.macro-parsers-common.series
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Define the normalized parser series record
sources:
  - path: bawan/macro/parsers/common.py
    startLine: 14
    endLine: 29
    digest: sha256:735af17b674256c0511aafb1790d2834c7ef559ef56b7dded91549de5e314e06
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

Defines the normalized series record shared by all macro syncers: a source-specific code, human-readable name, best-effort unit and frequency strings, dimension names in column order, and observations as (ISO date, dimension tuple, raw value string) entries.