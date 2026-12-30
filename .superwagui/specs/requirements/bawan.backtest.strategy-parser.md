---
id: bawan.backtest.strategy-parser
type: requirement
ears: event
status: confirmed
nature: technical
origin: explicit
confidence: 0.85
title: Strategy Parser
sources:
  - path: bawan/backtest/strategies/parser.py
    startLine: 222
    endLine: 236
    digest: sha256:77723c1c80d8fde3eff94b0787d40fb043810621d3d8ae59b5f1b51c1489d3e2
    certainty: static
  - path: bawan/backtest/strategies/parser.py
    startLine: 165
    endLine: 179
    digest: sha256:c5e5e011bea4c5900603869202927a6cbd66cc3eb94674404fef354849772be9
    certainty: static
  - path: bawan/backtest/strategies/parser.py
    startLine: 107
    endLine: 129
    digest: sha256:f845da9f0c62e9772f5943af6e83eb5ff460962e891dc8ef07ad72e2501e5b3c
    certainty: static
  - path: bawan/backtest/strategies/parser.py
    startLine: 50
    endLine: 88
    digest: sha256:a72ecea1b2a03259ec33e1cabc27347e875727e2204e2e5bc715999a6e19073e
    certainty: static
  - path: bawan/backtest/strategies/parser.py
    startLine: 274
    endLine: 359
    digest: sha256:4501be7079697c00df842525b7455a5b5b8a87da126d37dee4c87fca71fea45b
    certainty: static
  - path: bawan/backtest/strategies/parser.py
    startLine: 274
    endLine: 359
    digest: sha256:4501be7079697c00df842525b7455a5b5b8a87da126d37dee4c87fca71fea45b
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

WHEN parsing a mean reversion description, THE PARSER SHALL map integral values in 5-100 to ma_period and values in 0.001-0.2 to entry_threshold or exit_threshold depending on whether the description mentions entry or exit; WHEN parsing a momentum description, THE PARSER SHALL map integral values in 5-100 to lookback and values in 0.001-0.5 to threshold, and convert trailing-percent notation (e.g. '5%') to a fractional threshold by dividing by 100; WHEN parsing an RSI description, THE PARSER SHALL assign each integer to the first unfilled plausible slot from the rsi template: 5-30 becomes period, 15-35 becomes oversold, and 65-85 becomes overbought; WHEN a natural-language description is parsed without an LLM, THE PARSER SHALL route to the matching handler by keyword priority (SMA/moving-average-cross, RSI, MACD, Bollinger/band, momentum, EMA/exponential, breakout/channel, mean reversion); IF no keyword matches, THEN return a momentum configuration with template default parameters; WHEN a complex description is parsed with the LLM, THE PARSER SHALL invoke the configured BYOK LLM with a structured-JSON prompt listing available strategies and RETURN the parsed configuration marked method 'llm'; IF no LLM is configured or its provider package is missing, or the response is not a JSON object, THEN degrade to parse_simple and mark method 'simple_degraded'; WHEN a strategy configuration is validated, THE PARSER SHALL RETURN true only if its strategy_type names a known template and the provided parameters include every parameter that template requires.

Derives from maverick.backtesting.strategies.parser.parse-mean-reversion-strategy, maverick.backtesting.strategies.parser.parse-momentum-strategy, maverick.backtesting.strategies.parser.parse-rsi-strategy, maverick.backtesting.strategies.parser.parse-simple, maverick.backtesting.strategies.parser.parse-with-llm, maverick.backtesting.strategies.parser.validate-strategy