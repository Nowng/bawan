---
id: bawan.portfolio.market-adapter.longrange-routing
type: requirement
ears: event
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: portfolio market_adapter 接線
sources: []
edges:
  - type: derives_from
    to: bawan.market-data.price-range.span-routing
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN portfolio market_adapter.get_price_history 收到請求（含 start=None → end−365 天路徑），THE bawan/portfolio/market_adapter.py SHALL 改呼叫 fetch_adjusted_range（長區間自動受益于 yfinance 路徑）。