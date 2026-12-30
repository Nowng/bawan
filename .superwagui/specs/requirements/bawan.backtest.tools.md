---
id: bawan.backtest.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Tools
sources:
  - path: bawan/backtest/tools.py
    startLine: 210
    endLine: 230
    digest: sha256:b82f306079ecd323731f3f074d205675f611815e582edfc82149d1cb11f23023
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 168
    endLine: 206
    digest: sha256:8145930882137624200aaf7cc26bd48f3eac58c970a90269e8cd352dc00c4879
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 168
    endLine: 206
    digest: sha256:8145930882137624200aaf7cc26bd48f3eac58c970a90269e8cd352dc00c4879
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 118
    endLine: 164
    digest: sha256:a7d991f24500c734290e4d521a05a6e1e8fe4258d67a18f499fba72109abb3bf
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 76
    endLine: 114
    digest: sha256:594f314f47fba588f78ea23d8a3f1135246bc44a9a088cfc323bbf838cc0fa49
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 234
    endLine: 252
    digest: sha256:41491306c31752805b1578207044904900c528e2b6707cac5256b42cd3f56aa5
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 76
    endLine: 114
    digest: sha256:594f314f47fba588f78ea23d8a3f1135246bc44a9a088cfc323bbf838cc0fa49
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 118
    endLine: 164
    digest: sha256:a7d991f24500c734290e4d521a05a6e1e8fe4258d67a18f499fba72109abb3bf
    certainty: static
  - path: bawan/backtest/tools.py
    startLine: 282
    endLine: 293
    digest: sha256:12e39b665488cab6bf2f9f59842aa82f591044cd6d47cc0c2719ffb9ca8bea27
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
  - at: 2026-12-12
    by: agent
    action: create
  - at: 2026-12-12
    by: sensei
    action: transition
    note: user confirmed all after single review (2026-12-12)
  - at: 2026-12-25
    by: agent
    action: edit
    note: 對齊修復：citation 行號/digest 重錨定至現行程式（P1/P2 演化與文件转换），EARS 本文不變
---

WHEN a caller backtests a portfolio, THE BACKTESTING MCP SERVER SHALL backtest one strategy independently across each requested symbol and RETURN aggregated portfolio-level metrics, where total_return and average_sharpe are per-symbol averages and max_drawdown is the worst constituent drawdown rather than a joint-portfolio calculation; WHEN a caller requests a strategy comparison for a symbol, THE BACKTESTING MCP SERVER SHALL backtest the given (or default) set of strategies over the same history through the service and RETURN their ranking or an error status; WHEN a caller lists available strategies, THE BACKTESTING MCP SERVER SHALL RETURN every available rule-based strategy template with its default parameters, or an error status; WHEN a caller requests a Monte Carlo simulation for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL bootstrap-resample the backtest's trades (default 1000 simulations) through the service and RETURN the estimated return/drawdown distribution or an error status; WHEN a caller requests parameter optimization for a supported strategy (sma_cross, rsi, macd, bollinger, or momentum), THE BACKTESTING MCP SERVER SHALL grid-search the strategy's parameters through the service at the chosen optimization metric and level, ranked down to the top N, and RETURN the result or an error status; WHEN a caller submits a natural-language strategy description, THE BACKTESTING MCP SERVER SHALL parse it into a strategy type and parameters using the configured BYOK LLM when available and degrading to zero-dependency keyword parsing otherwise, then RETURN the validated strategy config with the parsing method, or a defaults message when parsing is incomplete; WHEN a caller requests a single-strategy backtest for a symbol with date range, initial capital, and strategy parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the metrics, trades, and analysis as a success payload, or an error status carrying the exception message when the run fails; WHEN a caller requests walk-forward analysis for a symbol and strategy, THE BACKTESTING MCP SERVER SHALL roll the strategy forward through repeated optimize/test windows (default 252-bar window, 63-bar step) via the service and RETURN the robustness results or an error status; WHEN the backtesting domain registers against an MCP server, THE BACKTESTING MODULE SHALL register all 12 backtesting tools with read-only annotations when the [backtesting] extra (vectorbt) is installed, or register zero tools with a single warning log when it is missing, and never raise either way.

Derives from maverick.backtesting.tools.backtesting-backtest-portfolio, maverick.backtesting.tools.backtesting-compare-strategies, maverick.backtesting.tools.backtesting-list-strategies, maverick.backtesting.tools.backtesting-monte-carlo-simulation, maverick.backtesting.tools.backtesting-optimize-strategy, maverick.backtesting.tools.backtesting-parse-strategy, maverick.backtesting.tools.backtesting-run-backtest, maverick.backtesting.tools.backtesting-walk-forward-analysis, maverick.backtesting.tools.register