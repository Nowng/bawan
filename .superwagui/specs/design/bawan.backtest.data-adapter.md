---
id: bawan.backtest.data-adapter
type: design-decision
ears: ubiquitous
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: TW data adapter for the backtest engine (service.fetch-frame)
sources:
  - path: docs/design/2026-12-12-bawan-spec-design.md
    startLine: 131
    endLine: 136
    digest: sha256:102f3ca0a7a7bff56e525a44951aad2eefb405743db16034d55e94b577b1c8a2
    certainty: static
edges: []
review:
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
---

THE BAUAN BACKTEST STACK SHALL insert a data-adapter layer between the market-data layer and the backtest engine that converts bawan's TW OHLCV frames into the engine's input format at the single junction `service.fetch-frame`, so the maverick-derived engine and strategy library run on TW data without the engine needing to know where its data came from.