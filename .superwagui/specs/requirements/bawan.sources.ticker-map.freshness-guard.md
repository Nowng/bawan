---
id: bawan.sources.ticker-map.freshness-guard
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 查詢觸發之新鲜度守衛（#12a 用戶裁決：阻擋式內嵌同步）
sources: []
edges:
  - type: related_to
    to: bawan.sources.ticker-map.isin-sync
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHILE 查詢進入 ticker_map，THE 模組 SHALL 先過 ensure_fresh()：last_sync 为空或 >7 天 → 觸發同步（阻擋式內嵌、三 mode 平行抓取 ~12MB/~5s、每週一次）；同步失敗 SHALL 有 30 分鐘冷卻（last_sync_attempt）且服務 stale 資料＋log 警告、绝不阻擋查詢；并发查詢 SHALL 受 single-flight lock 保護（僅一個同步在跑）。