---
id: bawan.backtest.engine
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest Engine
sources:
  - path: bawan/backtest/engine.py
    startLine: 234
    endLine: 273
    digest: sha256:410859ea5c069c9ef05347d94054aefe7fa412f4cd39a3e3d2d32da01eadfa2a
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 276
    endLine: 301
    digest: sha256:eaca2e8dc595d364ac39f38bc801d7ff2b6a65e1f7d6c69964f432feb47dea87
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 138
    endLine: 162
    digest: sha256:0a4e6c8170414f8606971b93b28766cb7865f80fc0df7d6266f5a26b94450eaf
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 371
    endLine: 487
    digest: sha256:e947fdfb8c68956690e07f8dc5e9a82e9fd207387d866e928bf019d9dd87901b
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 214
    endLine: 223
    digest: sha256:678529dffc6fe61f929872b936c8ce82b57497dea4891af23027028abd63e19c
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 165
    endLine: 184
    digest: sha256:a2a945fc568c7d04887acb266e9506c0abac2153b84ae7cbcbdc5898a0d5fbbb
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 187
    endLine: 211
    digest: sha256:c200800e313bf69d284a12977b15ee50ebfae9a1db877377dc39310afd567247
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 304
    endLine: 360
    digest: sha256:17ac781074eb9dfc1a21e045a071b419e86cf292390af0209f1e8e7050bd26da
    certainty: static
  - path: bawan/backtest/engine.py
    startLine: 98
    endLine: 115
    digest: sha256:0541481f6ef24c4fa8404f67e04c9104b8c2d80caaae5a2c345bc82d7812fc55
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

WHEN a portfolio's metrics are extracted, THE ENGINE SHALL build a BacktestMetrics with total and annualized return, Sharpe, Sortino, and Calmar ratios, maximum drawdown, win rate, Decimal profit factor with status, expectancy, trade counts, average win and loss, best and worst trade, average duration in days, Kelly criterion, recovery factor, and risk-reward ratio, collapsing every scalar through the safe-float default; WHEN trades are extracted, THE ENGINE SHALL return an empty list for a portfolio with no trades, and otherwise build one TradeRecord per readable trade row via model_validate with entry and exit dates and prices, size, P&L, return, and duration, supplying return as a dict key because the field's alias is the reserved word 'return'; WHEN the Kelly criterion is computed, THE ENGINE SHALL return 0.0 when the portfolio has no trades, no valid win rate, or degenerate or non-finite win and loss averages, and otherwise RETURN win rate times average win minus one minus win rate times average loss, over average win, clamped to the -100% to 25% range; WHEN the parameter grid is optimized, THE ENGINE SHALL validate the frame and optimization metric, raise ValueError when the grid produces no combinations, evaluate signal_fn at every combination in chunks sized by the settings when the combination count exceeds the chunk threshold, skip combinations whose simulation raises, and RETURN the top-N rows ranked best-first with best parameters and metric value, combinations tested and valid counts, ranking profit-factor results so no-losses status outranks finite, which outranks other statuses; WHEN the profit factor is computed, THE ENGINE SHALL return (None, 'no_trades') with no trades, (None, 'no_losses') when only profits exist, (None, 'no_realized_pnl') when there is neither profit nor loss, and otherwise the sum of positive trade P&L over the negated sum of negative P&L with status 'finite', using Decimal arithmetic over vectorbt's trade set including open marked-to-market P&L; WHEN the recovery factor is computed, THE ENGINE SHALL return total return divided by the absolute maximum drawdown, or 0.0 when either value is missing, zero, or NaN, or when the result is not finite; WHEN the risk-reward ratio is computed, THE ENGINE SHALL return 0.0 when there are no trades or degenerate or non-finite win and loss averages, and otherwise RETURN the absolute average winning P&L divided by the absolute average losing P&L; WHEN a backtest is run over a frame with entry and exit signals, THE ENGINE SHALL validate the frame and require the signals to match the frame length, simulate a daily vectorbt portfolio using the settings' initial capital, fees, and slippage, and RETURN a full-fidelity BacktestResult with extracted metrics and trades, equity curve and drawdown series, dates taken from the frame index, and the symbol, strategy, and parameters metadata; WHEN a frame is validated for backtesting or optimization, THE ENGINE SHALL reject None or empty frames, frames with fewer than the minimum row count, and frames lacking a close or Close column, and RETURN the close price Series once the frame passes.

Derives from maverick.backtesting.engine.extract-metrics, maverick.backtesting.engine.extract-trades, maverick.backtesting.engine.kelly-criterion, maverick.backtesting.engine.optimize-parameters, maverick.backtesting.engine.profit-factor, maverick.backtesting.engine.recovery-factor, maverick.backtesting.engine.risk-reward-ratio, maverick.backtesting.engine.run-backtest, maverick.backtesting.engine.validate-frame