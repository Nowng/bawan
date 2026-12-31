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
    endLine: 81
    digest: sha256:6686da8eb85badf7aca6c1a70d7a395e75056be8dda7a3a6d1a82794ba03611b
    certainty: static
  - path: bawan/brokerflow/tools.py
    startLine: 85
    endLine: 108
    digest: sha256:f4268bea0b01f059d585e782daca7d42ea1b74001243d2668a02901917f9fc6b
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

IF the BSR site answers 查無資料 — which is empirically indistinguishable across an invalid/nonexistent code, zero branch trades that day (halted or zero-volume), and not-yet-published data — THEN THE TOOLS SHALL return a normal result {status:"no_data", stock_id, trade_date, message} whose message lists the three possibilities and notes 僅限上市 4 碼代號，上櫃尚未支援. NO_DATA SHALL NOT be surfaced as a ToolError and SHALL NOT be cached.