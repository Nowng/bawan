---
id: bawan.macro.tools.macro-market-valuation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report market-level valuation percentiles
sources:
  - path: bawan/macro/tools.py
    startLine: 339
    endLine: 348
    digest: sha256:3fe7e5860357d8c6a45d310d4c44f9208843841fe90f945b394decc13a98930a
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

WHEN a caller requests market-level valuation, THE MARKET VALUATION TOOL SHALL return listed and OTC monthly valuation evidence (ERP, market-cap/GDP percentile ranks) with rule-based signals, explicitly not investment advice.