---
id: bawan.portfolio.tools.portfolio-correlation-analysis
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Analyze ticker correlation and diversification
sources:
  - path: bawan/portfolio/tools.py
    startLine: 187
    endLine: 200
    digest: sha256:087e2cd588b17650125b6fb33bcfe9a7d8057a13d19a848c6cdba4a91d2bcd4c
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

WHEN a caller requests correlation analysis, THE PORTFOLIO TOOL SHALL return the correlation matrix and diversification metrics for the given tickers, or the portfolio's holdings when tickers is omitted (requiring at least 2 holdings), with status success or error.