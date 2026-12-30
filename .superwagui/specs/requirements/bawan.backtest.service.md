---
id: bawan.backtest.service
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Service
sources:
  - path: bawan/backtest/service.py
    startLine: 370
    endLine: 540
    digest: sha256:3bf746a2f96f1eddac3062d9e00c881f9a6dde9179aca9988ffc2ab95bf479aa
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 277
    endLine: 322
    digest: sha256:9666229379f82ccb89e8409ed228eed00627836d2a85aaf45aea26841932ab20
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 117
    endLine: 126
    digest: sha256:5d083952710ca70c1a4fe1067080fc169a17041eadddea63d90e45ab72504116
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 326
    endLine: 366
    digest: sha256:643bed8fc68f8c3cd5bab9a2dd7c4461a827ae0f901cd39c254e14f2a44b00a6
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 242
    endLine: 273
    digest: sha256:7f9b219f7e3b43d18e381b687eea04b199ac6fcf4e33f890dfa1b793cfa5ee8c
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 213
    endLine: 238
    digest: sha256:eacde9aa1e17fff6f58d3f222794ca6bfab4ade0005a3eea04928b1b626205d5
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 162
    endLine: 209
    digest: sha256:47f067806554766fcba11ea75081dfba216d968f68e5345cb6de194603b639bf
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 128
    endLine: 158
    digest: sha256:95524e4171efe07e46a97a6b677d4f005a2ee51f93d3d7fba67b5ce3d137de85
    certainty: static
  - path: bawan/backtest/service.py
    startLine: 103
    endLine: 115
    digest: sha256:008f5f91bb85c82c4ce9885eff58a8ed311bc3f62cf0193a021b71a5ae936c40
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

WHEN a backtest_portfolio request arrives, THE BACKTESTING SERVICE SHALL run the same strategy on each symbol with bounded concurrency using initial capital split by position_size, aggregate average total return, average Sharpe, the worst (most negative) constituent max drawdown, and total trades, and RAISE a ValueError only if no symbol could be backtested; WHEN a compare_strategies request arrives, THE BACKTESTING SERVICE SHALL backtest the requested strategies (defaulting to sma_cross, rsi, macd, bollinger, momentum) over the 365-day default range with bounded concurrency, RETURN the comparison with per-strategy failures recorded, and RAISE a ValueError only when no strategy could be backtested at all; WHEN price history is needed for a symbol and date range, THE BACKTESTING SERVICE SHALL fetch it via the injected MarketDataService and lowercase-normalize the column names before any engine or strategy call; IF the fetch returns nothing or an empty frame, THEN IT SHALL raise a ValueError naming the symbol and range; WHEN a list_strategies request arrives, THE BACKTESTING SERVICE SHALL collect template info for every available strategy and RETURN a StrategyCatalog with the per-strategy infos, total count, and fixed trend_following/mean_reversion/momentum category groupings; WHEN a monte_carlo_simulation request arrives, THE BACKTESTING SERVICE SHALL first run the underlying single-symbol backtest over the resolved date range (365-day default) with the configured settings capital, then RETURN the analysis module's simulation results over the realized trades for the requested number of simulations; WHEN an optimize_strategy request arrives, THE BACKTESTING SERVICE SHALL resolve dates with a 730-day default lookback, fetch the price frame, build the parameter grid for the strategy and optimization level, and RETURN the engine's top-N optimization result for the chosen metric; WHEN a run_backtest request arrives for a symbol and strategy, THE BACKTESTING SERVICE SHALL resolve the date range with a 365-day default lookback, merge the supplied strategy parameter overrides into the strategy defaults, run the single-symbol backtest, and RETURN the result enriched with the analysis block, all under the analysis timeout; WHEN a single-symbol, single-strategy backtest is requested, THE BACKTESTING SERVICE SHALL fetch the normalized price frame, fall back to the strategy's default parameters when none are supplied, generate entry/exit signals, and run the pure engine with settings adjusted for the requested initial capital; WHEN any backtesting coroutine is executed, THE BACKTESTING SERVICE SHALL bound it by settings.analysis_timeout_seconds and, IF the timeout elapses, RAISE a ValueError with a clear timeout message instead of propagating the raw TimeoutError.

Derives from maverick.backtesting.service.backtest-portfolio, maverick.backtesting.service.compare-strategies, maverick.backtesting.service.fetch-frame, maverick.backtesting.service.list-strategies, maverick.backtesting.service.monte-carlo-simulation, maverick.backtesting.service.optimize-strategy, maverick.backtesting.service.run-backtest, maverick.backtesting.service.run-single-backtest, maverick.backtesting.service.run