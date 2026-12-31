---
id: bawan.brokerflow.service.attribution-date
type: requirement
ears: state
status: generated
nature: technical
origin: explicit
confidence: 0.85
title: Trade Date Attribution
sources:
  - path: bawan/brokerflow/service.py
    startLine: 85
    endLine: 96
    digest: sha256:cd7877fd93953951edb0d23516f3115ccf3fc1ed5a268e87020d225227d8e25b
    certainty: static
edges: []
review:
  - at: 2026-12-31
    by: agent
    action: create
    note: 來源設計：docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md（用戶核准；r1=05eea73）
---

WHILE determining the trade date for an on-demand fetch, THE SERVICE SHALL attribute data to today when today is a trading day (per bawan/market_data/trading_calendar.py TWSETradingCalendar, raising loudly on calendar failure with no silent fallback) and the current Asia/Taipei time is at or past the publication cutoff (default 16:00, configurable — the conservative end of the official 15:00–16:00 production window); otherwise attribution SHALL fall to the most recent trading day before today. Every stored row SHALL record fetched_at (actual UTC fetch time) for attribution auditing.