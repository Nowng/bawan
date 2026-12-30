---
id: bawan.portfolio.tools.portfolio-watchlist-create
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Create a uniquely named watchlist
sources:
  - path: bawan/portfolio/tools.py
    startLine: 360
    endLine: 367
    digest: sha256:5192a036f8c6c3ab525d23a1a0934685f2409b9d0605f12d80217052e648e96c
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
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller creates a watchlist, THE PORTFOLIO TOOL SHALL create a new named watchlist whose name must be unique, returning the created record with status success or an error status.