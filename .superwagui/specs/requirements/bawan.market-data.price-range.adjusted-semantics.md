---
id: bawan.market-data.price-range.adjusted-semantics
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 還原至今天語意＋近似調整因子（Q1a 用戶裁決）
sources:
  - path: bawan/sources/yfinance/daily_bars.py
    startLine: 104
    endLine: 224
    digest: sha256:06dd95764461a46cf527454ed412839109ac6536584721d8622dc11df65b330f
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 161
    endLine: 190
    digest: sha256:61bf9301b6aa677dfa8680319ed55bd3c9d836310523ad0327691035f7bf9386
    certainty: static
edges:
  - type: derives_from
    to: bawan.sources.yfinance.range-fetch
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE yfinance 路徑 SHALL 保留「還原至今天」語意：adjusted＝raw×(AdjClose/Close) 逐列還原（向後調整、天然以最新資料日為基準）；事件窗口由第一根 bar 的 day 延伸至今日、輸出再 slice 回 [start,end]（對齊 TWSE 路徑）；events 由 Dividends/Stock Splits 合成、因子由 AdjClose 比值跳變推導（實作時實測驗證 AdjClose 相對於最新資料日調整）；調整因子為近似值、SHALL 標註＋來源差異說明（不做與 TWSE 復權因子的等價性校正）。