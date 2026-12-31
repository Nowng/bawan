---
id: bawan.market-data.price-range.adjusted-range-contract
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: AdjustedRange 輸出契約
sources: []
edges:
  - type: related_to
    to: bawan.market-data.price-range.span-routing
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE fetch_adjusted_range SHALL 回傳 AdjustedRange（欄位：source[market:twse|yfinance]、market[上市|上櫃|興櫃|unknown]、name、bars、adjusted、events、notes）；market 以字面量表達、不得為 None（既有 TypeError 根因修復）。