---
id: bawan.portfolio.tools.portfolio-risk-adjusted-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run ATR-based risk-adjusted position analysis
sources:
  - path: bawan/portfolio/tools.py
    startLine: 155
    endLine: 167
    digest: sha256:0da926c209cfccb680e1261e6c0408c631c3f2425232b018a0aabe48f2de92fa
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

WHEN a caller requests risk-adjusted analysis, THE PORTFOLIO TOOL SHALL return ATR-based position sizing, stop, and target for the ticker at the given risk level, plus an existing-position block when the portfolio already holds it, with status success or error.