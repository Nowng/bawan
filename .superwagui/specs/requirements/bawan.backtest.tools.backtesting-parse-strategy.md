---
id: bawan.backtest.tools.backtesting-parse-strategy
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.9
title: Parse a natural-language strategy description
sources:
  - path: bawan/backtest/tools.py
    startLine: 352
    endLine: 371
    digest: sha256:39b44014fcd8c21639c492bd7e4b5419ed9f76be69d822ebb8d00cc3cd516459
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

WHEN a caller submits a natural-language strategy description, THE PARSE-STRATEGY TOOL SHALL parse it into a strategy type and parameters using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise, then validate the result and report success or a fallback to defaults.