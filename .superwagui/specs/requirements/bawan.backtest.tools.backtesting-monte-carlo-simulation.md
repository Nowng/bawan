---
id: bawan.backtest.tools.backtesting-monte-carlo-simulation
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Run a Monte Carlo trade simulation
sources:
  - path: bawan/backtest/tools.py
    startLine: 256
    endLine: 278
    digest: sha256:ea316cb1eba4afafcd2fb8113379f6ea77493aa1464782f64fd04a18d16f21ed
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

WHEN a caller requests a Monte Carlo simulation, THE MONTE-CARLO TOOL SHALL bootstrap-resample the backtest's trades — 1,000 simulations by default — via the backtesting service to estimate a return/drawdown distribution, returning the result or an error payload.