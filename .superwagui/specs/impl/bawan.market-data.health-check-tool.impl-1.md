---
id: bawan.market-data.health-check-tool.impl-1
type: impl-note
ears: null
status: confirmed
nature: technical
origin: inferred
confidence: 0.9
title: 財報健檢實作：mops/health_check＋services/health_check
sources:
  - path: bawan/market_data/mops/health_check.py
    startLine: 160
    endLine: 256
    digest: sha256:8533186d5ec818e11942c1c1085c5cecf2eae2c5c8160f031c6baa8f9e84b50d
    certainty: static
  - path: bawan/market_data/services/health_check.py
    startLine: 165
    endLine: 219
    digest: sha256:8d01afcf80a919317d69f32a53587b4a0920f07b736adc898176e6f1d19a7d6c
    certainty: static
edges:
  - type: related_to
    to: bawan.market-data.health-check-tool
review:
  - at: 2026-12-24
    by: agent
    action: create
    note: P2 Task 2 impl-note：六構面評分於 services/health_check.py，MOPS 資料面於
      mops/health_check.py，財報数字清理於 services/fundamentals_numeric.py。
  - at: 2026-12-24
    by: agent
    action: edit
    note: digest 重算。
  - at: 2026-12-24
    by: human
    action: transition
    note: 使用者裁示 confirm all（P2 Task 2 impl-note）。
---

