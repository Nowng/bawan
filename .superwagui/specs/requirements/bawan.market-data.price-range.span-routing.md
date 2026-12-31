---
id: bawan.market-data.price-range.span-routing
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 跨度路由：≤30 日 TWSE、>30 日 yfinance
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 79
    endLine: 96
    digest: sha256:988db164707a3245aca44845b26afeff6a39800b5d57cd9406be09bf9b92b9c2
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 42
    endLine: 42
    digest: sha256:a7d403d38a1743bbc7d3db2899e432dd5e80727a75dbc1eef8f916a53ed5fd7a
    certainty: static
edges: []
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

WHEN fetch_adjusted_range 收到請求（symbol、start、end），THE price-range 模組 SHALL 以 RANGE_SWITCH_DAYS=30 路由：跨度≤30 日走 TWSE 月抓路徑、跨度>30 日走 yfinance 路徑；使用者無感（來源差異僅以輸出標註呈現）。跨度以日曆日計（end-start+1）。