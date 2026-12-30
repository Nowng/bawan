---
id: bawan.backtest.screener-bridge.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 選股→回測橋接實作：run_screener_backtests＋工具壳
sources:
  - path: bawan/backtest/service_screener_bridge.py
    startLine: 152
    endLine: 238
    digest: sha256:26ef5eb8615c8f97fad643b3e55202227762a017dbe82905cac0480f1c7cbde9
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 375
    endLine: 404
    digest: sha256:9455b2679ffc08bb3744df0144c92bbd560144c88f9ee9e0dbdf42a9a305427a
    certainty: static
edges:
  - type: related_to
    to: bawan.backtest.screener-bridge
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P1 roadmap Task 4 impl-note（edges 回 requirement）
  - at: 2026-12-24
    by: agent
    action: edit
    note: 修正 tools.py citation 範圍 393-426→393-425（函式實際結束行；docstring 微調後重算 digest），P1
      roadmap Task 5 收尾
  - at: 2026-12-24
    by: sensei
    action: transition
    note: 使用者 review ok（m02133）：實作位置 citation verified。
---

