---
id: bawan.backtest.tools.backtesting-run-backtest
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run a single-strategy backtest
sources:
  - path: bawan/backtest/tools.py
    startLine: 76
    endLine: 114
    digest: sha256:594f314f47fba588f78ea23d8a3f1135246bc44a9a088cfc323bbf838cc0fa49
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

WHEN a caller requests a single-strategy backtest for a symbol with a strategy name, date range, initial capital, and strategy parameters, THE RUN-BACKTEST TOOL SHALL delegate to the backtesting service and RETURN a success payload carrying metrics, trades, and analysis, or an error payload with the exception message if the service raises.