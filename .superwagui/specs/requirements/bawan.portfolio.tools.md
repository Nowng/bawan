---
id: bawan.portfolio.tools
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Tools
sources:
  - path: bawan/portfolio/tools.py
    startLine: 319
    endLine: 345
    digest: sha256:364ce1f58bf6f4fecb4d59176c56c0e3630ae67c384d8f5a8ce7979acec9ae7e
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 84
    endLine: 104
    digest: sha256:f40011e5b2c092fac90f7167e43c321da0e506d3d9e97b1f42a004079bc469fa
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 204
    endLine: 221
    digest: sha256:d17594ead5a0f568383a2116cdb253fdabfa38806b03eb56f7045f3ba70ddf3c
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 121
    endLine: 137
    digest: sha256:0821238614a1dd8449072b390820493083365afd192f2e684a209f22ca92d51a
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 155
    endLine: 167
    digest: sha256:0da926c209cfccb680e1261e6c0408c631c3f2425232b018a0aabe48f2de92fa
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 171
    endLine: 183
    digest: sha256:1a13457d5034411d672a93541aac0f7474a92a923a0c7e8894fe518b6eaa435d
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 108
    endLine: 117
    digest: sha256:8a8721fde1664103672dfe30d49c26c6398bfab38c8152f61b6a0518f9793ef5
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 225
    endLine: 241
    digest: sha256:f24c36e75e7b79fb3c58cd3d58e501b15d3aa94565e2080c1f5a12acea914ec5
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 245
    endLine: 259
    digest: sha256:ec4ae304bba6619d42b742aaf0c20dfc1ea53af18d005d650e7ed2cf85230b1e
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 187
    endLine: 200
    digest: sha256:087e2cd588b17650125b6fb33bcfe9a7d8057a13d19a848c6cdba4a91d2bcd4c
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 121
    endLine: 137
    digest: sha256:0821238614a1dd8449072b390820493083365afd192f2e684a209f22ca92d51a
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 141
    endLine: 151
    digest: sha256:6cb9b4c289ae9e5fbc26f394aa6fb811a9dd974c3c535c73a3c16a54b5216a94
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 287
    endLine: 315
    digest: sha256:915203df1bf4673f111238909f15a1fdfaa0d8579e276c5474f7f09a76487269
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 319
    endLine: 345
    digest: sha256:364ce1f58bf6f4fecb4d59176c56c0e3630ae67c384d8f5a8ce7979acec9ae7e
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 287
    endLine: 315
    digest: sha256:915203df1bf4673f111238909f15a1fdfaa0d8579e276c5474f7f09a76487269
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 263
    endLine: 283
    digest: sha256:a7c212377f6d61fb7e1de6cf7800e1cb12bafb379cbe28a8da5dca1f3b1fa7d6
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 319
    endLine: 345
    digest: sha256:364ce1f58bf6f4fecb4d59176c56c0e3630ae67c384d8f5a8ce7979acec9ae7e
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 384
    endLine: 390
    digest: sha256:8a84992e69ace4620567e899a83802762e25330f56cb7f4664d9dec28943c911
    certainty: static
  - path: bawan/portfolio/tools.py
    startLine: 77
    endLine: 80
    digest: sha256:66f484e98980d3592e412b8d688be9f794b83ada817ec70773d55a5bd540f703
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

WHEN the portfolio://my-holdings resource is read, THE PORTFOLIO TOOL LAYER SHALL return a JSON string of the default user's and default portfolio's live-priced snapshot, stamped with status=success plus uri, description, and mimeType=application/json, for AI context rather than direct user invocation; on failure it SHALL return a JSON error envelope with the same uri instead of raising; WHEN portfolio_add_position is invoked, THE PORTFOLIO TOOL LAYER SHALL convert shares and purchase price to Decimal via str() and delegate to PortfolioService.add_position (add-or-average semantics), returning a success envelope with the position payload; any exception is caught and returned as a status=error envelope rather than propagating; WHEN portfolio_check_position_risk is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.check_position_risk (current versus projected portfolio risk if the shares were added at the entry price) and return the payload with status=success and portfolio_name; errors become status=error; WHEN portfolio_clear_portfolio is invoked without confirm=True, THE PORTFOLIO TOOL LAYER SHALL refuse with a status=error envelope ('Must set confirm=True to clear portfolio'); WHEN confirm is True it SHALL delete every position via PortfolioService.clear_portfolio and return the cleared count; errors become status=error; WHEN portfolio_compare_tickers is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.compare_tickers for the given tickers — or the portfolio's own holdings (which requires at least 2) when tickers is omitted — returning the payload with status=success; errors become status=error; WHEN portfolio_correlation_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.correlation_analysis for the given tickers — or the portfolio's holdings (requiring at least 2) when tickers is omitted — returning the correlation matrix and diversification payload with status=success; errors become status=error; WHEN portfolio_get_my_portfolio is invoked, THE PORTFOLIO TOOL LAYER SHALL return the full snapshot from PortfolioService.get_portfolio (every position plus live-priced metrics) with status=success merged into the payload; errors become a status=error envelope; WHEN portfolio_get_regime_adjusted_sizing is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.get_regime_adjusted_sizing, which scales the position by the SPY-detected market regime (bull = full risk, choppy/transitional = 75%, bear = 50%), and return the payload with status=success; errors become status=error; WHEN portfolio_get_risk_alerts is invoked, THE PORTFOLIO TOOL LAYER SHALL return alert_count plus serialized alerts (sector concentration, oversized positions, drawdown breaches) with status=success, or — WHEN the portfolio holds zero positions — a status=empty envelope with an empty alerts list; errors become status=error; WHEN portfolio_get_risk_dashboard is invoked, THE PORTFOLIO TOOL LAYER SHALL return the dashboard (total value, sector concentration, parametric VaR 95/99, unrealized P&L) with status=success and portfolio_name, or — WHEN the portfolio holds zero positions — a status=empty envelope with an explanatory message; errors become status=error; WHEN portfolio_remove_position is invoked, THE PORTFOLIO TOOL LAYER SHALL remove the given share count from the ticker — converting it to Decimal only when provided — or the entire position when shares is omitted, returning the service result envelope with status=success; errors become status=error; WHEN portfolio_risk_adjusted_analysis is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.risk_adjusted_analysis (ATR-based sizing/stop/target plus an existing-position block when the portfolio already holds the ticker) and return its payload with status=success; errors become status=error; WHEN portfolio_watchlist_add is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.add_watchlist_item; repeat calls for the same symbol add another entry rather than replacing it, and the item payload is returned with status=success; errors become status=error; WHEN portfolio_watchlist_brief is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.watchlist_brief, returning per-symbol notes, days-on-watchlist, and the current market-data price, with status=success; errors become status=error; WHEN portfolio_watchlist_create is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.create_watchlist, whose name must be unique, and return the created watchlist payload with status=success; errors become status=error; WHEN portfolio_watchlist_list is invoked, THE PORTFOLIO TOOL LAYER SHALL return every watchlist's ids, names, and descriptions in creation order with status=success and the watchlist count; errors become status=error; WHEN portfolio_watchlist_remove is invoked, THE PORTFOLIO TOOL LAYER SHALL delegate to PortfolioService.remove_watchlist_item and return the removal result with status=success; errors become status=error; WHEN register is called, THE PORTFOLIO TOOL LAYER SHALL register all twenty-one portfolio tools on the FastMCP server — read-only analysis tools with read_only_hint=True; add_position, watchlist_create, watchlist_add, journal add/close with non-destructive add hints; remove_position destructive+non-idempotent; clear_portfolio destructive+idempotent; watchlist_remove destructive+idempotent (every matching row deleted per call) — and mount the portfolio://my-holdings resource; WHEN configure has not been called, THE PORTFOLIO TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service) was not called') instead of serving any request, otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools.my-holdings-resource, maverick.maverick.portfolio.tools.portfolio-add-position, maverick.maverick.portfolio.tools.portfolio-check-position-risk, maverick.maverick.portfolio.tools.portfolio-clear-portfolio, maverick.maverick.portfolio.tools.portfolio-compare-tickers, maverick.maverick.portfolio.tools.portfolio-correlation-analysis, maverick.maverick.portfolio.tools.portfolio-get-my-portfolio, maverick.maverick.portfolio.tools.portfolio-get-regime-adjusted-sizing, maverick.maverick.portfolio.tools.portfolio-get-risk-alerts, maverick.maverick.portfolio.tools.portfolio-get-risk-dashboard, maverick.maverick.portfolio.tools.portfolio-remove-position, maverick.maverick.portfolio.tools.portfolio-risk-adjusted-analysis, maverick.maverick.portfolio.tools.portfolio-watchlist-add, maverick.maverick.portfolio.tools.portfolio-watchlist-brief, maverick.maverick.portfolio.tools.portfolio-watchlist-create, maverick.maverick.portfolio.tools.portfolio-watchlist-list, maverick.maverick.portfolio.tools.portfolio-watchlist-remove, maverick.maverick.portfolio.tools.register, maverick.maverick.portfolio.tools.require-service