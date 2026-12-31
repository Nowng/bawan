---
id: bawan.tech-debt.p3.signals-dispatch-table
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: signals dispatch table 重構
sources:
  - path: bawan/backtest/strategies/signals.py
    startLine: 64
    endLine: 97
    digest: sha256:ee0ddfa02fab10d9d77fbf6555e5f55e751054ad41edcfafca98a62d1507a6b4
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P3-2）
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: T1–T16 實作完成、結果與設計一致；Nowng 裁示轉入審查隊列
  - at: 2026-12-31
    by: Nowng
    action: transition
    note: 全量驗證綠（pytest 3727 passed、lint-imports 13 KEPT、ruff clean、mypy 0
      errors、citations 808/808、drift 0）；Nowng 裁示 confirm 2026-12-31
---

WHEN `generate_signals` 处理任何策略信号（bawan/backtest/strategies/signals.py:63，巢狀深度 14），THE SYSTEM SHALL 經 dispatch table（或逐策略 module）dispatch——信号數學與輸出與重構前一致（既有測試全程綠）。