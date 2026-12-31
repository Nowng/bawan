---
id: bawan.market-data.price-range.suffix-recovery
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: yfinance 失敗之 suffix recovery 與 TWSE fallback 標註
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 170
    endLine: 177
    digest: sha256:3c93a7765747f8ffdc6b91e72155f930109e86e52e4a84a90bb6a843cc0a6a1b
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 126
    endLine: 153
    digest: sha256:c10750db85383f7d3d233a0185e1bd1f6a89cf8d2bad9d39175619a29af980b6
    certainty: static
edges:
  - type: related_to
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
    note: 重錨定：T8–T11 插入使行號平移（引用內容與 digest 不變），EARS 本文不變
  - at: 2026-12-31
    by: agent
    action: edit
    note: Review M1——對照表未命中標的 probes 成功時 market 自成功 suffix 推導
      （.TW→上市、.TWO→上櫃、無法推導→unknown 字面量）；避免 recovered 資料被
      consumer gate 的 unknown 丢棄檢查無聲丟掉。EARS 本文不變（fallback 語意未改）。
      行號/digest 重錨定隨 M1–m3/n1–n3 全部完成後統一處理
---

IF yfinance 以主要 suffix 回傳空結果或錯誤，THEN price-range SHALL 先以另一候選 suffix 重试一次、再失敗才 fallback TWSE 月抓；fallback 成功時 SHALL 在輸出 notes 標註來源切換；IF 標的為興櫃（無 TWSE 路徑）且 yfinance 失敗，THEN 回傳既有「查無資料」錯誤、不偽造資料。