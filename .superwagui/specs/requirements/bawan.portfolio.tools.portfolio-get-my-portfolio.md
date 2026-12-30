---
id: bawan.portfolio.tools.portfolio-get-my-portfolio
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get full portfolio snapshot with live prices
sources:
  - path: bawan/portfolio/tools.py
    startLine: 108
    endLine: 117
    digest: sha256:8a8721fde1664103672dfe30d49c26c6398bfab38c8152f61b6a0518f9793ef5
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

WHEN a caller requests the portfolio, THE PORTFOLIO TOOL SHALL return every position plus live-priced metrics for the named portfolio, tagged with status success, or an error status on failure.