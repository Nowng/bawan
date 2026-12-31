---
id: bawan.market-data.price-range.history-depth
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 移除 12 個月人为上限、有資料就回
sources:
  - path: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md
    startLine: 188
    endLine: 191
    digest: sha256:b174dcfb2b416e575665438b59a7fe47887dbeda1d5767361b0ecd3ca5be535e
    certainty: static
  - path: bawan/sources/yfinance/daily_bars.py
    startLine: 104
    endLine: 224
    digest: sha256:06dd95764461a46cf527454ed412839109ac6536584721d8622dc11df65b330f
    certainty: static
edges:
  - type: related_to
    to: bawan.sources.yfinance.range-fetch
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHILE 請求跨度超過 12 個月，THE yfinance 路徑 SHALL 回傳實際可得之歷史深度（個股可追溯到 1990 年代；加權指數 ^TWII 自 1997-07-02）；IF 請求早於最早資料日，THEN 回傳既有資料＋範圍標註；IF 完全無資料，THEN 回傳既有「查無資料」錯誤。