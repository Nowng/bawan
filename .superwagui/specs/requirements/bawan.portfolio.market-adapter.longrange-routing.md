---
id: bawan.portfolio.market-adapter.longrange-routing
type: requirement
ears: event
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: portfolio market_adapter 接線
sources:
  - path: bawan/portfolio/market_adapter.py
    startLine: 108
    endLine: 151
    digest: sha256:a07fc683536cc960db27bd32cc64779ff2b33c68d076948792c5d2800193d9c9
    certainty: static
  - path: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md
    startLine: 173
    endLine: 178
    digest: sha256:abbf1447e773959a2223197c4ccbfddbaf4c585e4bc19225d9310100994ba848
    certainty: static
edges:
  - type: derives_from
    to: bawan.market-data.price-range.span-routing
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
  - at: 2026-12-31
    by: agent
    action: edit
    note: 重錨定：T9–T14 重構改寫引用區間，行號/digest 重錨至現行函式範圍，EARS 本文不變
---

WHEN portfolio market_adapter.get_price_history 收到請求（含 start=None → end−365 天路徑），THE bawan/portfolio/market_adapter.py SHALL 改呼叫 fetch_adjusted_range（長區間自動受益于 yfinance 路徑）。