---
id: bawan.backtest.tools.backtesting-optimize-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Grid-search strategy parameters
sources:
  - path: bawan/backtest/tools.py
    startLine: 210
    endLine: 230
    digest: sha256:b82f306079ecd323731f3f074d205675f611815e582edfc82149d1cb11f23023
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

WHEN a caller requests parameter optimization, THE OPTIMIZE-STRATEGY TOOL SHALL grid-search the strategy's parameters — for sma_cross, rsi, macd, bollinger, or momentum only — via the backtesting service against the chosen optimization metric and level, returning the top-N results or an error payload.