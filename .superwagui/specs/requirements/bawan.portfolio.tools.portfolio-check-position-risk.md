---
id: bawan.portfolio.tools.portfolio-check-position-risk
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run pre-trade position risk check
sources:
  - path: bawan/portfolio/tools.py
    startLine: 225
    endLine: 241
    digest: sha256:f24c36e75e7b79fb3c58cd3d58e501b15d3aa94565e2080c1f5a12acea914ec5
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

WHEN a caller checks position risk, THE PORTFOLIO TOOL SHALL compare current versus projected portfolio risk if the given shares of the ticker were added at the entry price, returning the result with status success and the portfolio name, or an error status.