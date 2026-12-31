---
id: bawan.brokerflow.tools.no-data-semantics
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Broker Flow NO_DATA Semantics
sources: []
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

IF the BSR site answers 查無資料 — which is empirically indistinguishable across an invalid/nonexistent code, zero branch trades that day (halted or zero-volume), and not-yet-published data — THEN THE TOOLS SHALL return a normal result {status:"no_data", stock_id, trade_date, message} whose message lists the three possibilities and notes 僅限上市 4 碼代號，上櫃尚未支援. NO_DATA SHALL NOT be surfaced as a ToolError and SHALL NOT be cached.