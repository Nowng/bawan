---
id: bawan.macro.tools.macro-market-sentiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report broad-market sentiment dashboard
sources:
  - path: bawan/macro/tools.py
    startLine: 352
    endLine: 361
    digest: sha256:50edc00865e6a1eb57f4b9cba539111a72aaa56d2e2a6760fde7f75206c45ce1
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

WHEN a caller requests broad-market sentiment, THE MARKET SENTIMENT TOOL SHALL return margin-balance year-over-year and 3-month direction, turnover change, net settlement flow, and index momentum with volume-price divergence and fund-flow flags as structured evidence.