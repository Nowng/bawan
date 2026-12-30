---
id: bawan.macro.analytics.derive
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run the generic derivation engine
sources:
  - path: bawan/macro/analytics.py
    startLine: 793
    endLine: 899
    digest: sha256:ec6cc042bd290d4af532239550c9b09facdf963ca0bed0e70fbf6853f2b85ad1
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller requests a derived computation, THE DERIVE ENGINE SHALL validate each leg (tool-based or raw source/code/dims) and apply the requested op — yoy, mom, pct_rank, or zscore per leg; spread or ratio over exactly two date-aligned legs; or composite via per-leg z-score normalization and weighting on common dates with optional threshold-cross detection — returning method, citations, and an errors list (never built-in signals) instead of raising on unknown ops or malformed legs.