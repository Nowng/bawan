---
id: bawan.brokerflow.tools.ranking-contract
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Broker Branch Ranking Tool
sources:
  - path: bawan/brokerflow/tools.py
    startLine: 57
    endLine: 82
    digest: sha256:efb6984800b4f99bef62d6345e2508719aaa74649b5c64e0cb10bc5d11b1500c
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
  - at: 2026-12-31
    by: agent
    action: edit
    note: 審查修復：explicit trade_date 矩陣——歸屬日不在 store 改為 fetch-then-serve；真實過去日未覆蓋報錯對齊實現消息（design §6.3）
---

WHEN get_broker_branch_ranking is called, THE TOOL SHALL validate stock_id against ^\d{4}$ (failure → InvalidArgument), accept optional trade_date (YYYY-MM-DD or YYYYMMDD), top_n (default 20, range 1..100) and sort_by (buy_shares default, sell_shares, net_shares). The default trade_date SHALL resolve to today's attribution date with on-demand fetch (never more than one trading day behind, per the _resolve_date precedent in bawan/briefing/service.py). An explicit trade_date that is a non-trading day or a future date SHALL raise InvalidArgument; an explicit today before the publication cutoff SHALL serve the attribution date's data with a note 指定日尚未發布; an explicit date that equals the attribution date but is absent from the store SHALL be fetched on demand and then served (fetch-then-serve); an explicit past date that is neither the attribution date nor in the store SHALL raise an explicit error stating 未覆蓋——BSR 無歷史查詢，資料自首次使用日起累積；或該日無分點成交 with no silent fallback to another day. Results aggregate all price-ladder rows per branch and output {status:"success", stock_id, trade_date, sort_by, coverage:{fetched_at, note?}, rows:[{rank, branch_code, branch_name, buy_shares, sell_shares, net_shares, buy_amount, sell_amount}]} with amounts as Σ(price×shares) computed in Decimal and rounded to 2 places.