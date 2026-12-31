---
id: bawan.sources.ticker-map.store-ops
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: store：query/search/insert/delete/replace＋原子寫入＋merge-on-write
sources:
  - path: bawan/sources/ticker_map/store.py
    startLine: 100
    endLine: 330
    digest: sha256:2bb4ffbf71f9ab47b7d137c0c8902b0e563938ab450044196109cef877af5234
    certainty: static
  - path: bawan/sources/ticker_map/store.py
    startLine: 302
    endLine: 313
    digest: sha256:1f78d00ec0f345f2f4827494d19fd6b9ba32373c9e47cea22e99d2d26f6f6229
    certainty: static
  - path: bawan/sources/ticker_map/store.py
    startLine: 315
    endLine: 330
    digest: sha256:996b0def452f864ffb46e0b983e12ec3782e4d4dd8ff4cfe6a8ec081874b692c
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

WHEN 呼叫 store 操作，THE ticker_map SHALL 提供：lookup_by_twse、search（三欄位皆可查：公司名稱子串／twse_code／yf_symbol）、insert（twse_code 重複時拋錯）、delete、replace（upsert）；寫入 SHALL 原子（tmp＋os.replace）並受 threading.Lock 保護；載入 SHALL lazy（首次使用時）且以 mtime 偵測外部變更後重讀；寫入 SHALL merge-on-write（重讀最新檔再套用變更、不覆蓋外部編輯）。