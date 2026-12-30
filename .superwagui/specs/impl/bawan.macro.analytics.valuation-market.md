---
id: bawan.macro.analytics.valuation-market
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Build a per-market valuation block
sources:
  - path: bawan/macro/analytics.py
    startLine: 489
    endLine: 539
    digest: sha256:51e5a5b364f8d02e64a91f161129fbd68b9017fa82387a33e2f4f91884c88160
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

Builds one market's valuation block — PE, PBR (market value per share over book value per share), E/P (100/PE with non-positive PE filtered out), ERP (E/P minus the 10-year government bond yield, with percentile rank), market-cap-to-GDP with percentile rank, and turnover — collecting per-leg errors instead of raising.