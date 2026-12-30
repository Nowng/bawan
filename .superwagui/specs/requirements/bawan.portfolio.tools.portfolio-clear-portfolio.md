---
id: bawan.portfolio.tools.portfolio-clear-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Clear portfolio only with explicit confirmation
sources:
  - path: bawan/portfolio/tools.py
    startLine: 141
    endLine: 151
    digest: sha256:6cb9b4c289ae9e5fbc26f394aa6fb811a9dd974c3c535c73a3c16a54b5216a94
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

WHEN a caller clears the portfolio, THE PORTFOLIO TOOL SHALL refuse with an error status unless confirm=True is set, and otherwise remove every position via the service, returning the cleared count with status success.