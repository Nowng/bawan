---
id: bawan.macro.tools.macro-business-cycle
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the cross-source business-cycle dashboard
sources:
  - path: bawan/macro/tools.py
    startLine: 296
    endLine: 306
    digest: sha256:2701083e19705adf9e5a548b062cbb9ad1b2ca1541bfa5ebefd6c3260dcf3b4d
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

WHEN a caller requests the business-cycle dashboard, THE BUSINESS CYCLE TOOL SHALL combine NDC signal, score, and leading/coincident/lagging indicators with cross-source CBC context (rates, GNP, prices, employment) and return a phase interpretation (expansion, peak_risk, recovery, contraction) with signals flags as structured evidence, not investment advice.