---
id: bawan.market-data.price-range.no-source-mixing
type: constraint
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.95
title: 來源整段切換、不逐日混接（anti-goal）
sources: []
edges:
  - type: related_to
    to: bawan.market-data.price-range.span-routing
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（r5
      已核准）
---

THE longrange 實作 SHALL NOT silently 混用兩來源於同一快取快照：每次 refresh 由 provider 重抓整個跨度、來源以「整段」為單位切換；SHALL NOT 在 yfinance 失敗時靜默降級成錯誤資料（fallback 必須標註）；SHALL NOT 以 monkey-patching 或修改上游套件方式實作。