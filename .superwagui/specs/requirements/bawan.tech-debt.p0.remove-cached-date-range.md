---
id: bawan.tech-debt.p0.remove-cached-date-range
type: requirement
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: 移除死函數 cached_date_range
sources:
  - path: docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md
    startLine: 64
    endLine: 64
    digest: sha256:d94d04feee8a6fcb2d8938d38628b0766a1bd3876993f76ac8e4223c676e3d65
    certainty: static
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-1）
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

bawan/market_data 的 price_history_store 模組 shall not 包含 `cached_date_range`（bawan/market_data/price_history_store.py:240）——死函數 removal：全 corpus 零引用，刪除為零行為變更。