---
id: bawan.backtest.tools.backtesting-export-signals
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Export strategy signals as factor records
sources:
  - path: bawan/backtest/tools.py
    startLine: 168
    endLine: 206
    digest: sha256:8145930882137624200aaf7cc26bd48f3eac58c970a90269e8cd352dc00c4879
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

WHEN a caller exports a strategy's signal, THE SIGNAL-EXPORT TOOL SHALL return one flat {ticker, date, value: 1.0|0.0} record per bar — shaped for the factor domain's IC/quantile/turnover tools — without running a backtest or persisting anything, plus a record count; failures surface as error payloads.