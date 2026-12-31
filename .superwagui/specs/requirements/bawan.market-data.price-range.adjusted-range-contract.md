---
id: bawan.market-data.price-range.adjusted-range-contract
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: inferred
confidence: 0.9
title: AdjustedRange 輸出契約
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 64
    endLine: 76
    digest: sha256:0f1e03449516b03676d444359188878a46b86356c07e1e28dd09f8240661ec17
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 79
    endLine: 96
    digest: sha256:988db164707a3245aca44845b26afeff6a39800b5d57cd9406be09bf9b92b9c2
    certainty: static
edges:
  - type: related_to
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
    note: 重錨定：T8–T11 插入使行號平移（引用內容與 digest 不變），EARS 本文不變
---

THE fetch_adjusted_range SHALL 回傳 AdjustedRange（欄位：source[market:twse|yfinance]、market[上市|上櫃|興櫃|unknown]、name、bars、adjusted、events、notes）；market 以字面量表達、不得為 None（既有 TypeError 根因修復）。