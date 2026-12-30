---
id: bawan.macro.analytics.market-sentiment
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Build the market-sentiment dashboard
sources:
  - path: bawan/macro/analytics.py
    startLine: 584
    endLine: 645
    digest: sha256:71b4e7dea10e3f266677bf1d764c75e73bbec397a53e20b8a55f901fcd91292f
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

WHEN a caller requests market sentiment, THE MARKET-SENTIMENT DASHBOARD SHALL report margin balance, daily-average turnover, the stock index, and transfer deposits with their trends, emitting heuristic signals for margin expansion or fading, 3-month transfer cash inflow or outflow, and price-volume divergence (index up while turnover shrinks), and stating its method and data limitations. Missing indicators land in errors rather than aborting the dashboard.