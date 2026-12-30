---
id: bawan.portfolio.tools.portfolio-get-risk-alerts
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get current portfolio risk alerts
sources:
  - path: bawan/portfolio/tools.py
    startLine: 263
    endLine: 283
    digest: sha256:a7c212377f6d61fb7e1de6cf7800e1cb12bafb379cbe28a8da5dca1f3b1fa7d6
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

WHEN a caller requests risk alerts, THE PORTFOLIO TOOL SHALL return sector-concentration, oversized-position, and drawdown-threshold alerts for the portfolio, or an empty status with no alerts when the portfolio holds no positions.