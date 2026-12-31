---
id: bawan.brokerflow.service.ensure-day-data
type: requirement
ears: event
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: On-Demand Day Data Ensure
sources:
  - path: bawan/brokerflow/service.py
    startLine: 101
    endLine: 136
    digest: sha256:9d06a352d719d8f18ae13ad10151819b8888f4abfc50972089baa79ee4613431
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHEN a tool invocation needs day data for a (stock_id, trade_date) key, THE SERVICE SHALL return cached store rows without re-fetching when that key already exists; otherwise it SHALL call the BSR client, parse the CSV, and upsert the rows into the store. NO_DATA outcomes SHALL NOT be written to the store (politeness: repeated queries for halted or cold stocks re-fetch, bounded by call frequency; same-stock same-day data-bearing fetches stay at most one request per day).