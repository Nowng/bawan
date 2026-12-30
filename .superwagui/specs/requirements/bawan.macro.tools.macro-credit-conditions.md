---
id: bawan.macro.tools.macro-credit-conditions
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Report the credit-conditions dashboard
sources:
  - path: bawan/macro/tools.py
    startLine: 329
    endLine: 335
    digest: sha256:175bb8a84cc29835224396ba46a634b8af74b27500531a28ec6d25399bda9076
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

WHEN a caller requests credit conditions, THE CREDIT CONDITIONS TOOL SHALL return a dashboard of loan, consumer-loan, mortgage, M1B, and M2 year-over-year growth plus settlement-deposit contribution, with credit_expanding and credit_overheating flags as structured evidence.