---
id: bawan.technical.price-tools.longrange-routing
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: price_tools 接線：移除 MAX_MONTHS＋來源標註＋指標接線（Q6a）
sources:
  - path: bawan/technical/price_tools.py
    startLine: 152
    endLine: 206
    digest: sha256:920f4ce4e5cee9978e6bd73c72f8e883953bc3a3e44a70b7a71787398e5f9a88
    certainty: static
  - path: bawan/technical/price_tools.py
    startLine: 210
    endLine: 287
    digest: sha256:f2805777b5d37636f4453ff6c96ef011a3c2c5ad3b89ea8344c5c268e4f8a004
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

WHEN get_adjusted_price_history 收到請求，THE bawan/technical/price_tools.py SHALL 改呼叫 fetch_adjusted_range（移除 MAX_MONTHS=12 上限；parse_months 格式驗證保留）、輸出加上來源行（TWSE 或 yfinance＋調整說明）；WHEN get_technical_indicators 收到請求（預設 7 個月），THE 函式 SHALL 同样接線 fetch_adjusted_range（Q6a 用戶裁決：>30 日走 yfinance）；單月路徑（get_stock_history／simple）SHALL NOT 變動；docstring SHALL 更新來源說明。