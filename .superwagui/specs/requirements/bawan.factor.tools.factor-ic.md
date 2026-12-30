---
id: bawan.factor.tools.factor-ic
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute factor IC statistics from records
sources:
  - path: bawan/factor/tools.py
    startLine: 49
    endLine: 56
    digest: sha256:2bb0d31e6fc613a0af027b7e179bebd77aad59efd271365a0ee8505bc15657c3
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

WHEN a caller submits factor records (ticker/date/value rows) with a look-ahead horizon, THE FACTOR TOOL MODULE SHALL compute daily cross-sectional Spearman IC statistics — ic series, ic_mean, ic_std, icir, t_stat, and coverage — through the factor service and RETURN the statistics dict. IF any failure occurs, THE FACTOR TOOL MODULE SHALL return the tool error contract {"status": "error", "error": str(exc)} instead of raising.