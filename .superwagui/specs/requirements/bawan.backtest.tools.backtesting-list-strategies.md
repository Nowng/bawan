---
id: bawan.backtest.tools.backtesting-list-strategies
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: List available strategy templates
sources:
  - path: bawan/backtest/tools.py
    startLine: 297
    endLine: 306
    digest: sha256:49b93b32406c0e9bc6c982382b35c573f65f9f5dcbc9d23a558b60a7450adaa9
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

WHEN a caller lists strategies, THE LIST-STRATEGIES TOOL SHALL return the available rule-based strategy templates with their default parameters, narrowed to a single strategy when a name is given; failures surface as error payloads.