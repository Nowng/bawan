---
id: bawan.backtest.tools-ml
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Backtest ML Tools
sources:
  - path: bawan/backtest/tools_ml.py
    startLine: 79
    endLine: 108
    digest: sha256:c2b514a8086b5f57d130e9fb6f28b7c84214638fa7e8e92cd164bf6d761048a1
    certainty: static
  - path: bawan/backtest/tools_ml.py
    startLine: 112
    endLine: 130
    digest: sha256:654be6ba84be482572c279301daf60b1562d55d2b88b8d2104e35a1efaaf7df2
    certainty: static
  - path: bawan/backtest/tools_ml.py
    startLine: 18
    endLine: 47
    digest: sha256:6143b5114c8ffc5926d500f9a39ac2f3ac20cbc9781d8067c13f6c2e15547a99
    certainty: static
  - path: bawan/backtest/tools_ml.py
    startLine: 51
    endLine: 75
    digest: sha256:91c497924b54ac59f358a3a0a5b3902eee4e0288447c38e104165a86365d2a6b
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

WHEN a caller requests market-regime analysis for a symbol, THE BACKTESTING MCP SERVER SHALL classify bear/sideways/bull regimes through the service using the requested method — hmm (actually a GaussianMixture fit, name kept for backward compatibility), kmeans, or threshold — silently falling back to threshold when history is too short to fit a statistical model, and RETURN per-bar regime assignments whose probabilities are the fitted model's real posterior when one exists, otherwise an honest one-hot, never a fabricated uniform distribution; WHEN a caller requests a strategy ensemble over multiple symbols, THE BACKTESTING MCP SERVER SHALL create and backtest a weighted ensemble of the base strategies through the service using the chosen weighting method, and RETURN the ensemble backtest or an error status; WHEN a caller requests an ML-strategy backtest for a symbol with a model type (ml_predictor, adaptive, ensemble, or regime_aware), train/test ratio, and model parameters, THE BACKTESTING MCP SERVER SHALL run the backtest through the backtesting service and RETURN the result or an error status; WHEN a caller requests ML predictor training for a symbol, THE BACKTESTING MCP SERVER SHALL train the chosen model (default random forest) over the price history through the service, targeting multi-period returns above a threshold, and RETURN the trained model metrics or an error status.

Derives from maverick.backtesting.tools-ml.backtesting-analyze-market-regimes, maverick.backtesting.tools-ml.backtesting-create-strategy-ensemble, maverick.backtesting.tools-ml.backtesting-run-ml-strategy-backtest, maverick.backtesting.tools-ml.backtesting-train-ml-predictor