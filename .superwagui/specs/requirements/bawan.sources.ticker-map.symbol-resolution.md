---
id: bawan.sources.ticker-map.symbol-resolution
type: requirement
ears: event
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: resolve_yf_symbol：表內優先、表外候選清單
sources:
  - path: bawan/sources/ticker_map/store.py
    startLine: 153
    endLine: 165
    digest: sha256:29084bf9b91511c6aba1d4cc7b27925b3a03be8de56ef12ec6eee1f1ee2f497e
    certainty: static
edges:
  - type: related_to
    to: bawan.sources.ticker-map.store-ops
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN 解析 yfinance 代號，THE ticker_map SHALL 以 resolve_yf_symbol：表內命中 → 回傳Stored yf_symbol（含 delisted 項目——是否可用由呼叫端決定）；表內未命中 → 回傳候選清單 [.TW, .TWO]（依序），供路由器探测。