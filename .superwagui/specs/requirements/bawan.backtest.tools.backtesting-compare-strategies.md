---
id: bawan.backtest.tools.backtesting-compare-strategies
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Compare and rank strategies on one symbol
sources:
  - path: bawan/backtest/tools.py
    startLine: 282
    endLine: 293
    digest: sha256:12e39b665488cab6bf2f9f59842aa82f591044cd6d47cc0c2719ffb9ca8bea27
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

WHEN a caller compares strategies on the same symbol, THE COMPARE-STRATEGIES TOOL SHALL backtest each requested strategy (or the default set) via the backtesting service and RETURN a ranking; failures surface as error payloads.