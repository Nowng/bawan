---
id: bawan.market-data.price-range.suffix-recovery
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: yfinance 失敗之 suffix recovery 與 TWSE fallback 標註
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

IF yfinance 以主要 suffix 回傳空結果或錯誤，THEN price-range SHALL 先以另一候選 suffix 重试一次、再失敗才 fallback TWSE 月抓；fallback 成功時 SHALL 在輸出 notes 標註來源切換；IF 標的為興櫃（無 TWSE 路徑）且 yfinance 失敗，THEN 回傳既有「查無資料」錯誤、不偽造資料。