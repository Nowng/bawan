---
id: bawan.sources.ticker-map.freshness-guard
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 查詢觸發之新鲜度守衛（#12a 用戶裁決：阻擋式內嵌同步）
sources:
  - path: bawan/sources/ticker_map/store.py
    startLine: 173
    endLine: 210
    digest: sha256:5e2be185ab86addb80fb4f2a42169ccee1ebf2c4085e7641435e482c4220b8b8
    certainty: static
  - path: bawan/sources/ticker_map/store.py
    startLine: 129
    endLine: 137
    digest: sha256:2a452cb89662ff8431a190100955ba7dbda49c09534f7b829f219acde709b8d0
    certainty: static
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