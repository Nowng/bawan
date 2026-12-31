---
id: bawan.market-data.price-range.no-source-mixing
type: constraint
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 來源整段切換、不逐日混接（anti-goal）
sources:
  - path: bawan/market_data/services/price_range.py
    startLine: 79
    endLine: 96
    digest: sha256:988db164707a3245aca44845b26afeff6a39800b5d57cd9406be09bf9b92b9c2
    certainty: static
  - path: bawan/market_data/services/price_range.py
    startLine: 1
    endLine: 22
    digest: sha256:69ed65a235d503389d52bb8dda9a8b1d94776005a94418d4d0ff3e0f78e8b6ed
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
    note: 重錨定：src[0] T8–T11 行號平移（digest 不變）；src[1] module docstring 因 T9–T11 Specs 清單擴寫 [1,20]→[1,22]，EARS 本文不變
---

THE longrange 實作 SHALL NOT silently 混用兩來源於同一快取快照：每次 refresh 由 provider 重抓整個跨度、來源以「整段」為單位切換；SHALL NOT 在 yfinance 失敗時靜默降級成錯誤資料（fallback 必須標註）；SHALL NOT 以 monkey-patching 或修改上游套件方式實作。