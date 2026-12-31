---
id: bawan.sources.ticker-map.isin-merge
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: 同步 merge 策略：新上市插入、下市標記、manual 不動
sources:
  - path: bawan/sources/ticker_map/sync.py
    startLine: 186
    endLine: 227
    digest: sha256:1a368e5e6fd5d51bab24338fee0bdbf657b6a3972ad3cb3e40fce1bb34e2ddf6
    certainty: static
  - path: bawan/sources/ticker_map/sync.py
    startLine: 55
    endLine: 61
    digest: sha256:d6f7b047447b52b549429c6f1c460b1c1820cfb6f924706e1741e426b7d4c4b2
    certainty: static
edges:
  - type: derives_from
    to: bawan.sources.ticker-map.isin-sync
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN 同步完成解析，THE ticker_map SHALL 執行 merge：新代號 → insert（origin=isin_sync、yf_symbol 依慣例 上市→.TW／上櫃·興櫃→.TWO、不做逐 symbol 探测）；表內 origin=isin_sync 且官方表已無之項目 → 標記 delisted=true（保留項目、路由器照常服務；delisted≠不可用）；origin=manual 之項目 SHALL NOT 受同步影響；isin_sync 項目之名稱/市場欄位 SHALL 随官方表更新；成功後 SHALL 更新 last_sync；回傳 SyncResult{added,updated,delisted,duration}＋log 摘要。