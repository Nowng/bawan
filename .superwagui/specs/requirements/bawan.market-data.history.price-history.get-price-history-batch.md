---
id: bawan.market-data.history.price-history.get-price-history-batch
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.9
title: Batch-fetch OHLCV history with per-ticker isolation
sources:
  - path: bawan/market_data/history/price_history.py
    startLine: 83
    endLine: 123
    digest: sha256:b8aca73e4093da2be06fba5eb3a2da996240811c5bbdfbfad5323be102f3c3b9
    certainty: static
edges: []
review:
  - at: 2026-12-23
    by: agent
    action: create
  - at: 2026-12-23
    by: sensei
    action: transition
    note: owner-authorized bulk confirm of rtk-delta candidates (decision m01241,
      2026-12-23)
---

WHEN a caller requests OHLCV history for multiple tickers, THE PRICE HISTORY BATCH TOOL SHALL fetch each ticker with per-ticker isolation — a single bad ticker's failure is captured in its own results entry — while a shared invalid date range or a ticker count above the 50-ticker limit fails the whole call; the happy path always carries top-level status success with success_count, error_count, and the ticker list.