---
id: bawan.market-data.price-range.span-routing
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 跨度路由：≤30 日 TWSE、>30 日 yfinance
sources: []
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN fetch_adjusted_range 收到請求（symbol、start、end），THE price-range 模組 SHALL 以 RANGE_SWITCH_DAYS=30 路由：跨度≤30 日走 TWSE 月抓路徑、跨度>30 日走 yfinance 路徑；使用者無感（來源差異僅以輸出標註呈現）。跨度以日曆日計（end-start+1）。