---
id: bawan.portfolio.tools.register
type: impl-note
ears: null
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Register portfolio tools with honest annotations
sources:
  - path: bawan/portfolio/tools.py
    startLine: 412
    endLine: 442
    digest: sha256:968bf3733a50740fed45cbf4b360fe04a1e371cff9780b147040fe785e5a1b14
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

Registers the portfolio tools on the registrar with read-only/add/remove/clear annotations, registering portfolio_optimize only when the portfolio-opt extra is importable (otherwise logging one warning), plus the portfolio://my-holdings resource.