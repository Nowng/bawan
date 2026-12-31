---
id: bawan.brokerflow.tools.summary-contract
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Broker Branch N-Day Summary Tool
sources:
  - path: bawan/brokerflow/tools.py
    startLine: 86
    endLine: 111
    digest: sha256:09c8db67f40f98bdcfcf61184deb72fe16b5cc48e71d1e30275621b6fbe82375
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHEN get_broker_branch_summary is called with stock_id, days (default 5, range 1..60) and top_n (default 30), THE TOOL SHALL first ensure the latest attribution-day data under the same rules as ranking (ensure failure with existing store data → serve results plus note 今日資料更新失敗; ensure failure with an empty store → raise UpstreamUnavailable), aggregate over the most recent `days` covered trade_dates present in the store (coverage days, not calendar days), sum per branch total_buy_shares, total_sell_shares, net_shares, active_days, buy_amount and sell_amount, sort by total activity (buy+sell) and return the top_n rows as {status, stock_id, window:{requested_days, dates_present[], first_date, last_date}, coverage_note, rows}. The coverage_note SHALL state the actual covered day count and that history accumulates from first use because BSR offers no historical query — honest coverage is a first-class requirement. If the store holds no data for the stock outside the empty-store raise case, THE TOOL SHALL return status "no_data" with a cold-start coverage note.