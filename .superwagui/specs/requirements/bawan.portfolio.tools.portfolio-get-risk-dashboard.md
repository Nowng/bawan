---
id: bawan.portfolio.tools.portfolio-get-risk-dashboard
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get portfolio risk dashboard
sources:
  - path: bawan/portfolio/tools.py
    startLine: 204
    endLine: 221
    digest: sha256:d17594ead5a0f568383a2116cdb253fdabfa38806b03eb56f7045f3ba70ddf3c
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

WHEN a caller requests the risk dashboard, THE PORTFOLIO TOOL SHALL return total value, sector concentration, parametric VaR at 95/99, and total unrealized P&L for the portfolio, or an empty status when the portfolio holds no positions.