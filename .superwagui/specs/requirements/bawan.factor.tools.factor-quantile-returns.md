---
id: bawan.factor.tools.factor-quantile-returns
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compute quantile-bucketed forward returns
sources:
  - path: bawan/factor/tools.py
    startLine: 60
    endLine: 70
    digest: sha256:2833e5b686d623882be2f9dcb3c7871dc2f296350ead277aebba63f87cdc1a8e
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

WHEN a caller submits factor records with a look-ahead horizon and quantile count, THE FACTOR TOOL MODULE SHALL bucket them into daily rank-based quantiles, compute look-ahead returns per bucket through the factor service, and report the spread between the highest and lowest quantile (quantile 1 being the lowest). IF any failure occurs, THE FACTOR TOOL MODULE SHALL return the tool error contract {"status": "error", "error": str(exc)} instead of raising.