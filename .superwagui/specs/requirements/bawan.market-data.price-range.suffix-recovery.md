---
id: bawan.market-data.price-range.suffix-recovery
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: yfinance 失敗之 suffix recovery 與 TWSE fallback 標註
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 151
    endLine: 158
    digest: sha256:3c93a7765747f8ffdc6b91e72155f930109e86e52e4a84a90bb6a843cc0a6a1b
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 121
    endLine: 148
    digest: sha256:c10750db85383f7d3d233a0185e1bd1f6a89cf8d2bad9d39175619a29af980b6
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
---

IF yfinance 以主要 suffix 回傳空結果或錯誤，THEN price-range SHALL 先以另一候選 suffix 重试一次、再失敗才 fallback TWSE 月抓；fallback 成功時 SHALL 在輸出 notes 標註來源切換；IF 標的為興櫃（無 TWSE 路徑）且 yfinance 失敗，THEN 回傳既有「查無資料」錯誤、不偽造資料。