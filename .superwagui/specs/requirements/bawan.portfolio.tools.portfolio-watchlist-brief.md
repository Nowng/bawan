---
id: bawan.portfolio.tools.portfolio-watchlist-brief
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Get intelligence brief for a watchlist
sources:
  - path: bawan/portfolio/tools.py
    startLine: 394
    endLine: 401
    digest: sha256:51a5cbc70bc26fd77af4ca8137a2436d6307612d3ec57f8d65434f9eee7ff798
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

WHEN a caller requests a watchlist brief, THE PORTFOLIO TOOL SHALL return notes, days on watchlist, and the current market-data price for every symbol on the watchlist, with status success or error.