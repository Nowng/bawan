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
    digest: sha256:60945a2d09f1cc66f4fdd16155080f1fdc1a3ced027c1a9ac250745cdc444379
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

