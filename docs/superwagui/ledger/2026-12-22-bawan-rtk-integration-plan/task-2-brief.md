# Task 2 brief — rtk A2/A3: 2 new strategies (stochastic_cross, bbands_breakout)

Goal: port parallel-rtk's two missing strategies into bawan's backtest stack:
templates (+2 → 14), signal branches (+2), parser branches (+2), catalog
filtering by name, categories mapping.

## Source semantics (port verbatim, adapt to bawan messages)

From /mnt/md0/raid0_home/sensei/works/temp/vectorbt/parallel-rtk/src/parallel_rtk/:

- `strategies.py` S3 `bbands_breakout(prices, window=20, alpha=2.0)`:
  entry = close > BB upper, exit = close < BB middle, both via `_hold_state`.
  Bands via rtk `indicators.bollinger(close, window, alpha)` (MA ± alpha·std ddof=0;
  bawan already has a `vbt.BBANDS.run(close, window=, alpha=)` bollinger branch —
  reuse the same vbt call).
- `strategies.py` S7 `stochastic_cross(prices, k_window=14, d_window=3,
  oversold=20.0, overbought=80.0)`: %K = 100·(close − roll_min_k)/(roll_max_k − roll_min_k)
  with roll_min/max = rolling(k_window, min_periods=k_window).min/max of low/high;
  %D = rolling(k_window → no: d_window, min_periods=d_window).mean of %K.
  entry = %K crosses above %D AND %K < oversold; exit = crosses below AND %K > overbought,
  via `_hold_state`. Validation: oversold < overbought (ValueError), alpha > 0 for
  bbands (ValueError). bawan has NO stochastic indicator — implement the M4-031
  formula inline in signals.py.
- Helpers to port: `_crossed_above(a, b) = (a > b) & (a.shift(1) <= b.shift(1))`;
  `_crossed_below(a, b) = (a < b) & (a.shift(1) >= b.shift(1))`; `_hold_state`
  → bawan's generate_signals returns (entries, exits) bool Series — express
  `_hold_state` result as state-transition pairs: entries = state & ~prev,
  exits = ~state & prev (prev = state.shift(1) filled False).

## bawan target conventions

- templates.py: STRATEGY_TEMPLATES dict[str, dict[str, Any]] — keys
  {"name","description","parameters","optimization_ranges","code"}; add
  "stochastic_cross" and "bbands_breakout" after "breakout".
  stochastic_cross parameters: k_window=14, d_window=3, oversold=20.0, overbought=80.0
  (ranges: k_window [5,9,14,21], d_window [3,5], oversold [10,20,30], overbought [70,80,90]).
  bbands_breakout parameters: window=20, alpha=2.0 (ranges: window [10,15,20,30],
  alpha [1.5,2.0,2.5,3.0]).
- signals.py: generate_signals(frame, strategy_type, params) — add two elif
  branches + private `_stochastic_cross_signals` / `_bbands_breakout_signals`.
  Missing close → existing ValueError; stochastic missing high/low → ValueError
  naming the columns (bawan style: "Missing 'high'/'low' column in price data.
  Available columns: ...").
- parser.py: parse_simple keyword chain — insert "stochastic" and "bbands"
  branches BEFORE the existing "band" match ("bbands" contains "band" as a
  substring — the chain head must claim it first). Param extraction positional,
  mirroring _parse_breakout: bbands "bbands breakout 20 2.5" →
  window=20, alpha=2.5; stochastic "stochastic 9 3" → k_window=9, d_window=3.
- service.py: list_strategies(strategy_name: str | None = None) — None → full
  catalog (14); name → single-entry catalog; unknown name → ValueError
  "Unknown strategy: {name}" (tool layer converts to error dict).
  Categories: add bbands_breakout → trend_following, stochastic_cross →
  mean_reversion (zone-based like RSI).
- tools.py: backtesting_list_strategies(strategy_name: str | None = None)
  forwards to service; error path unchanged.

## Interfaces from earlier tasks (do not change)

- Task 1 artifacts untouched; 11 rtk strategies already in templates/signals/parser.

## Test file: tests/backtest/test_rtk_strategies.py

Synthetic constructions (probed, deterministic):

- bbands frame: 40 flat bars @100 + 5 bars @110 jump + 10 bars drop @100,
  high=close+0.5 low=close-0.5 → hold-state events: entries [40], exits [45].
  Warmup: first 19 bars no events (vbt BBANDS MA(20) NaN).
- stochastic frame: 40 bars linspace(100,70) decline + 5×+0.3 uptick + 30×+1.6
  rally + 10×-0.25 dip, high=close+0.5 low=close-0.5 → events: entries [29],
  exits [75]. Warmup: first 15 bars no events.
- Assert exact event bars + condition checks at flagged bars (recompute %K/%D
  in-test with the M4-031 formula) + warmup silence + entries/exits mutually
  exclusive + bool dtype + full-length.
- Validation: stochastic oversold>=overbought → ValueError; bbands alpha<=0 →
  ValueError; stochastic missing high/low → ValueError.
- Parser: "bbands breakout" → bbands_breakout (NOT bollinger — the substring
  trap); "stochastic cross" → stochastic_cross; regressions: existing
  descriptions keep their matches ("Bollinger bands with 20 period and 2.5
  std dev" → bollinger; "breakout channel" → breakout). Param extraction tests.
- Catalog: len(STRATEGY_TEMPLATES)==14; list_strategies() total_count==14 and
  categories contain the new keys; list_strategies(strategy_name="sma_cross")
  → total_count 1 + complete parameters (default_parameters + optimization_ranges);
  unknown name → ValueError; tool-level error dict via stub (strategy_name
  passthrough).
- Update existing count assertions 12→14: tests/backtest/test_init.py:114,269;
  tests/backtest/test_templates.py:94; tests/backtest/test_service.py:293
  (rename test_list_strategies_returns_all_12_templates → ..._14_templates).

## Verify / commit

- RED: `cd /home/sensei/works/stock/bawan-mcp && .venv/bin/python -m pytest tests/backtest/test_rtk_strategies.py -q` → fail (missing branches).
- GREEN: same file + tests/backtest/ → all pass.
- Full suite unchanged count + new tests.
- Commit: `git add bawan/backtest/strategies/ bawan/backtest/service.py bawan/backtest/tools.py tests/backtest/ && git commit`

Budget: moderate.
