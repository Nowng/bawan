---
id: bawan.sources.ticker-map.entry-schema
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 對照表資料檔結構（#11a 用戶裁決）
sources: []
edges:
  - type: related_to
    to: bawan.sources.ticker-map.store-ops
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE ticker_map 模組 SHALL 以 in-package JSON 檔 bawan/sources/ticker_map/data/ticker_map.json 保存 entries（入版控；欄位：company_name、twse_code、yf_symbol、market[上市|上櫃|興櫃]、origin[manual|isin_sync]、delisted、updated_at）；同步 meta（last_sync、last_sync_attempt）SHALL 置於 gitignored sidecar sync_meta.json（免每週 git churn）。