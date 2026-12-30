---
id: bawan.portfolio.tools.portfolio-remove-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Remove shares from a position
sources:
  - path: bawan/portfolio/tools.py
    startLine: 121
    endLine: 137
    digest: sha256:0821238614a1dd8449072b390820493083365afd192f2e684a209f22ca92d51a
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

WHEN a caller removes from a ticker, THE PORTFOLIO TOOL SHALL remove the given share count (or the entire position when omitted) via the service and return the result with status success, or an error status on failure.