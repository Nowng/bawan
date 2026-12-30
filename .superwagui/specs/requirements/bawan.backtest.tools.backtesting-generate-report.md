---
id: bawan.backtest.tools.backtesting-generate-report
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Generate an HTML backtest report
sources:
  - path: bawan/backtest/tools.py
    startLine: 118
    endLine: 164
    digest: sha256:a7d991f24500c734290e4d521a05a6e1e8fe4258d67a18f499fba72109abb3bf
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

WHEN a caller requests a backtest report, THE GENERATE-REPORT TOOL SHALL run the backtest via the backtesting service, write a self-contained HTML report under the caller-supplied out_dir (default "reports"), and RETURN concise stats plus the report path; IF any step raises, THEN it SHALL RETURN an error payload.