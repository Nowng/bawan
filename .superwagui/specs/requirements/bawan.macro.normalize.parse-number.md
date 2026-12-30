---
id: bawan.macro.normalize.parse-number
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Parse numeric strings with markers and ranges
sources:
  - path: bawan/macro/normalize.py
    startLine: 91
    endLine: 107
    digest: sha256:eafc80369b7d5b9886aff1fb58e30a6f1cc4763e814425b7485d04b3428cd9e1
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

WHEN given a numeric string, THE VALUE NORMALIZER SHALL return its float value, stripping leading revision markers (r/p), thousands-separator commas, and mapping positive ranges like "4.25-4.50" to their midpoint; missing input yields None and unparseable input raises ValueError.