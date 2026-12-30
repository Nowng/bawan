---
id: bawan.portfolio.tools.portfolio-add-position
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Add or average into a portfolio position
sources:
  - path: bawan/portfolio/tools.py
    startLine: 84
    endLine: 104
    digest: sha256:f40011e5b2c092fac90f7167e43c321da0e506d3d9e97b1f42a004079bc469fa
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

WHEN a caller adds a position, THE PORTFOLIO TOOL SHALL add (or average into) the ticker in the named portfolio via the service, converting shares and price to Decimal, and return the position snapshot with status success, or an error status on failure.