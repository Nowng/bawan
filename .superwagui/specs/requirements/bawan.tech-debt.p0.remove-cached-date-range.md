---
id: bawan.tech-debt.p0.remove-cached-date-range
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 移除死函數 cached_date_range
sources: []
edges: []
review:
  - at: 2026-12-30
    by: Nowng
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-30-tech-debt-cleanup-design.md（P0-1）
---

bawan/market_data 的 price_history_store 模組 shall not 包含 `cached_date_range`（bawan/market_data/price_history_store.py:240）——死函數 removal：全 corpus 零引用，刪除為零行為變更。