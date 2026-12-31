---
id: bawan.brokerflow.store.broker-branch-flow
type: requirement
ears: ubiquitous
status: generated
nature: technical
origin: explicit
confidence: 0.9
title: Broker Branch Flow Store
sources:
  - path: bawan/brokerflow/store.py
    startLine: 78
    endLine: 128
    digest: sha256:df70c18df98484ea5a28608baf4a8b1081c98f85d98bfc16a761880465844b5d
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

THE BROKER FLOW STORE SHALL persist rows of (trade_date DATE, stock_id VARCHAR(4), branch_code VARCHAR(8), branch_name VARCHAR(64), price DECIMAL(10,2), buy_shares BIGINT, sell_shares BIGINT, fetched_at DATETIME UTC) in table broker_branch_flow on a domain-local MetaData, carrying UNIQUE(trade_date, stock_id, branch_code, price) and INDEX(stock_id, trade_date), and SHALL upsert idempotently (same key overwrites shares and fetched_at) using dialect-specific insert (sqlite_insert/pg_insert) with savepoint race guard, following the bawan/market_data/price_history_store.py pattern without generation CAS.