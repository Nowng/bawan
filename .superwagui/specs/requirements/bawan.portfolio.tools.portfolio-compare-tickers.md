---
id: bawan.portfolio.tools.portfolio-compare-tickers
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compare tickers or portfolio holdings side by side
sources:
  - path: bawan/portfolio/tools.py
    startLine: 171
    endLine: 183
    digest: sha256:1a13457d5034411d672a93541aac0f7474a92a923a0c7e8894fe518b6eaa435d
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

WHEN a caller requests a comparison, THE PORTFOLIO TOOL SHALL compare the given tickers side by side, or the portfolio's holdings when tickers is omitted (requiring at least 2 holdings), returning the service result with status success or error.