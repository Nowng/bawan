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
    startLine: 148
    endLine: 190
    digest: sha256:da4d2b1875a5232549fc6a6fecd7a87b355de9d160809750e62a801fb8c7949b
    certainty: static
  - path: bawan/technical/price_tools.py
    startLine: 194
    endLine: 261
    digest: sha256:bf9521b264dd3ec1dd4d9a089ddc10ee0f5f9d503682d762744b72234cc8a270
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
---

WHEN get_adjusted_price_history 收到請求，THE bawan/technical/price_tools.py SHALL 改呼叫 fetch_adjusted_range（移除 MAX_MONTHS=12 上限；parse_months 格式驗證保留）、輸出加上來源行（TWSE 或 yfinance＋調整說明）；WHEN get_technical_indicators 收到請求（預設 7 個月），THE 函式 SHALL 同样接線 fetch_adjusted_range（Q6a 用戶裁決：>30 日走 yfinance）；單月路徑（get_stock_history／simple）SHALL NOT 變動；docstring SHALL 更新來源說明。