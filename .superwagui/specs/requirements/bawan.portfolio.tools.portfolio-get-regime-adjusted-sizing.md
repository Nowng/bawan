---
id: bawan.portfolio.tools.portfolio-get-regime-adjusted-sizing
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get market-regime-adjusted position sizing
sources:
  - path: bawan/portfolio/tools.py
    startLine: 245
    endLine: 259
    digest: sha256:ec4ae304bba6619d42b742aaf0c20dfc1ea53af18d005d650e7ed2cf85230b1e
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

WHEN a caller requests regime-adjusted sizing, THE PORTFOLIO TOOL SHALL return position size scaled by the current SPY-detected market regime — full risk in bull, 75% in choppy/transitional, 50% in bear — with status success or error.