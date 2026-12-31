---
id: bawan.factor.service.fetch-close
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Fetch Close prices per factor ticker
sources:
  - path: bawan/factor/service.py
    startLine: 78
    endLine: 98
    digest: sha256:0c372718717c3a37aeec3dcba0f4ed55951ba608fe4b86dfc2274b5ed0f4f70d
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

WHEN a factor panel is supplied, THE FACTOR SERVICE SHALL fetch each ticker’s Close price history over the panel’s date range from the market-data seam, skipping tickers without usable history and raising ValueError when no ticker has any price history.