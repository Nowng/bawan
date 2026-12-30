---
id: bawan.tech-debt.p3.signals-dispatch-table
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: signals dispatch table 重構
sources:
  - path: bawan/backtest/strategies/signals.py
    startLine: 63
    endLine: 63
    digest: sha256:a0bd2baea595ad22375761774e01412f4c7a493445b702bc30f5048ef3550a7d
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P3-2）
---

WHEN `generate_signals` 处理任何策略信号（bawan/backtest/strategies/signals.py:63，巢狀深度 14），THE SYSTEM SHALL 經 dispatch table（或逐策略 module）dispatch——信号數學與輸出與重構前一致（既有測試全程綠）。