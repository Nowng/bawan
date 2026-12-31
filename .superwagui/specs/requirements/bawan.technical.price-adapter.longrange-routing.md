---
id: bawan.technical.price-adapter.longrange-routing
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: PriceHistoryAdapter 接線（Path B 快取長區間修復）
sources:
  - path: bawan/technical/price_adapter.py
    startLine: 83
    endLine: 122
    digest: sha256:f493b7ac409fc25a53e02114d558a40a332d6c8c73adcef53497ad12e0d5e07c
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

WHEN PriceHistoryAdapter.get_price_history 收到長區間請求，THE bawan/technical/price_adapter.py SHALL 改呼叫 fetch_adjusted_range（修復既有 "Incomplete price history refresh" 失敗路徑）；快取語意 SHALL NOT 變動（PriceHistoryService 整段重抓、_validate_history 保留）；來源切換 SHALL 以 log 記錄（DataFrame 路徑無 notes 通道——r2 Q5 自決）。