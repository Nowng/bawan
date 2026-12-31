---
id: bawan.market-data.price-range.capped-fallback
type: requirement
ears: optional
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: TWSE fallback 時間上限（#13a 用戶裁決）
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 227
    endLine: 256
    digest: sha256:768c62f6854c46616fd5c0f1b1b42a15291488ae5522661acbbb7f2c03b3f480
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 43
    endLine: 44
    digest: sha256:bbaf0f24a3126d85cfde5c0b9c3819af320e08a2bfe7e5447f551253805090ee
    certainty: static
edges:
  - type: related_to
    to: bawan.market-data.price-range.suffix-recovery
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

WHERE yfinance 失敗且需 fallback TWSE，IF 估算 TWSE 抓取時間（跨度月數×1.31s）＞30s（≈跨度＞24 個月），THEN price-range SHALL 不執行 fallback、直接回錯誤＋note（避免 60+ 月請求爆掉 MCP tool timeout 與 429 限速）；否則 SHALL 執行 fallback 並標註。