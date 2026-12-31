---
id: bawan.market-data.price-range.capped-fallback
type: requirement
ears: optional
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: TWSE fallback 時間上限（#13a 用戶裁決）
sources: []
edges:
  - type: related_to
    to: bawan.market-data.price-range.suffix-recovery
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHERE yfinance 失敗且需 fallback TWSE，IF 估算 TWSE 抓取時間（跨度月數×1.31s）＞30s（≈跨度＞24 個月），THEN price-range SHALL 不執行 fallback、直接回錯誤＋note（避免 60+ 月請求爆掉 MCP tool timeout 與 429 限速）；否則 SHALL 執行 fallback 並標註。