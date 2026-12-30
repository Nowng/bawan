---
id: bawan.macro.tools.macro-derive
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute custom derived series from the cache
sources:
  - path: bawan/macro/tools.py
    startLine: 375
    endLine: 394
    digest: sha256:755380cfa857ff71d5d50c4d5e9da3bf0723595a55713e2d34e4e80958a71065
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

WHEN a caller requests a custom derived calculation, THE DERIVE TOOL SHALL compute yoy, mom, pct_rank, zscore, spread, ratio, or composite operations over cached series — legs referenced by source/code/dims or by an existing analysis tool's series key — honoring window, weights, and threshold parameters, and return the derived series with parameter metadata.