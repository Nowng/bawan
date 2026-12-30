---
id: bawan.portfolio.tools-journal
type: requirement
ears: event
status: confirmed
nature: business
origin: explicit
confidence: 0.85
title: Portfolio Journal Tools
sources:
  - path: bawan/portfolio/tools_journal.py
    startLine: 151
    endLine: 194
    digest: sha256:f1040c8bc0b533a9fa74e165193515f07b07df1f40a0d5298e5c1f520e33554e
    certainty: static
  - path: bawan/portfolio/tools_journal.py
    startLine: 60
    endLine: 94
    digest: sha256:7062924d94b541e9aff4bb306ea923a0665daa65a9411b0155f4f59c2de06a0a
    certainty: static
  - path: bawan/portfolio/tools_journal.py
    startLine: 98
    endLine: 113
    digest: sha256:7a124833eede1f42421de5a3c02b2ad6c6552091fbaf95fa05550e76ed1d8e98
    certainty: static
  - path: bawan/portfolio/tools_journal.py
    startLine: 117
    endLine: 133
    digest: sha256:a6cbe78c5ca28ed472e5e666c4a24193035beb3c031dfe01dcf5930470d0a4b0
    certainty: static
  - path: bawan/portfolio/tools_journal.py
    startLine: 137
    endLine: 147
    digest: sha256:0c22a8a1dccd514a48d9a79735c62df5f45dda9ca5bc62bd73e64517a808c9a6
    certainty: static
  - path: bawan/portfolio/tools_journal.py
    startLine: 40
    endLine: 46
    digest: sha256:9497420412f28a019b5c4b6ad1f40654cbce186ed3b1fd777e87433cb47d9f9b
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

WHEN portfolio_get_strategy_performance is invoked with compare=True, THE JOURNAL TOOL LAYER SHALL return every strategy ranked by expectancy descending (mode=comparison, rank and total_trades=win_count+loss_count injected, strategy_tag ignored); WHEN compare is False it SHALL require a strategy_tag (else status=error 'strategy_tag is required when compare is False'), returning single-strategy win/loss/expectancy/profit-factor with total_trades injected and mode=single, or found=False with a 'close some trades with this tag first' message when no data exists; errors become status=error; WHEN portfolio_journal_add_trade is invoked with an entry_date, THE JOURNAL TOOL LAYER SHALL first validate it parses as ISO 8601 (date or datetime), returning a status=error envelope with an example-formatted message when it does not; otherwise it SHALL convert entry_price and shares to Decimal via str() (subcent precision, finite and positive enforced by the service) and record the open trade, naive dates as UTC, returning the _trade_payload; any service exception becomes status=error; WHEN portfolio_journal_close_trade is invoked, THE JOURNAL TOOL LAYER SHALL convert the exit price to Decimal via str() and delegate to JournalService.close_trade, which computes PnL automatically (long: exit-entry, short: entry-exit), multiplies by shares, rounds to cents ROUND_HALF_UP, and recomputes strategy performance for every trade tag; the result is returned via _trade_payload, and any exception becomes status=error; WHEN portfolio_journal_list_trades is invoked, THE JOURNAL TOOL LAYER SHALL delegate to JournalService.list_trades with optional symbol, status (open/closed), and strategy_tag filters plus a default limit of 50, newest entry date first, returning serialized trades and the count under status=success; errors become status=error; WHEN portfolio_journal_review is invoked, THE JOURNAL TOOL LAYER SHALL return the full trade detail — including the side-aware pnl_pct populated only once closed — with found=True and trade_status carrying the open/closed state; WHEN the service finds no entry it SHALL return status=success with found=False and the entry_id; errors become status=error; WHEN no journal_service was configured, THE JOURNAL TOOL LAYER SHALL raise RuntimeError('portfolio.tools: configure(service, journal_service) was not called with a journal_service') instead of serving any journal tool; otherwise return the wired service.

Derives from maverick.maverick.portfolio.tools-journal.portfolio-get-strategy-performance, maverick.maverick.portfolio.tools-journal.portfolio-journal-add-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-close-trade, maverick.maverick.portfolio.tools-journal.portfolio-journal-list-trades, maverick.maverick.portfolio.tools-journal.portfolio-journal-review, maverick.maverick.portfolio.tools-journal.require-journal-service