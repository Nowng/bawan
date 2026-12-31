---
id: bawan.brokerflow.tools.no-data-semantics
type: requirement
ears: unwanted
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Broker Flow NO_DATA Semantics
sources:
  - path: bawan/brokerflow/tools.py
    startLine: 57
    endLine: 82
    digest: sha256:efb6984800b4f99bef62d6345e2508719aaa74649b5c64e0cb10bc5d11b1500c
    certainty: static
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

IF the BSR site answers 查無資料 — which is empirically indistinguishable across an invalid/nonexistent code, zero branch trades that day (halted or zero-volume), and not-yet-published data — THEN THE TOOLS SHALL return a normal result {status:"no_data", stock_id, trade_date, message} whose message lists the three possibilities and notes 僅限上市 4 碼代號，上櫃尚未支援. NO_DATA SHALL NOT be surfaced as a ToolError and SHALL NOT be cached.