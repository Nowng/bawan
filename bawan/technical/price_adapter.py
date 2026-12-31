"""Price-history source for the technical domain (P2d Task B glue, contract §3).

This is glue code, not a verbatim port (contract §3/§6); the
``bawan.technical.price-adapter.longrange-routing`` spec cites
``get_price_history``.
It exists because maverick's ``TechnicalService`` consumes a price-history
source with the single method ``get_price_history(symbol, start, end) ->
pandas.DataFrame`` (adjusted OHLCV bars, ``DatetimeIndex``, one row per
trading day), while bawan's full ``MarketDataService`` is P3a scope.
``PriceHistorySource`` is the Protocol that seam; ``PriceHistoryAdapter``
implements it over the ``bawan.market_data.services.price_range`` span router
(≤30-day spans → TWSE/TPEx monthly fetch; longer spans → yfinance bulk
fetch, long-range-price-yfinance design §6.3). P3a may replace the adapter
with the real ``MarketDataService`` behind the same Protocol — that is the
point of the Protocol.

Adjusted-price equivalence caveat (impl-map Risks #2, documented not blocking):
the maverick reference stack fetched yfinance auto-adjusted US-style bars;
this adapter uses TWSE 還原權息 (backward-adjusted) bars via
``fetch_exright_events`` + ``adjust_bars``. Same semantics (every price
before an ex-date multiplied by the event factor ``reference / close_before``),
different data source, per the domain design. For spans >30 days the router
switches to yfinance with event-composed approximate factors — factor
semantics unchanged, source differs, and the router's notes record this
(logged here; the DataFrame path has no notes channel, design Q5).

Cache-snapshot note (long-range design §6.5): after a long-span refresh the
snapshot prices carry Yahoo adjusted semantics — the ``md_price_bars``
schema is unchanged; this restates the Risks #2 note above for the
yfinance path.

Symbols are TW-only 4-digit TWSE/OTC codes; the market (上市/上櫃/興櫃) is
detected inside the router, not passed in.
"""

import asyncio
import logging
from datetime import date
from typing import TYPE_CHECKING, Protocol

import pandas as pd

from ..market_data.services.price_range import fetch_adjusted_range

if TYPE_CHECKING:
    from ..platform.api_client import TWSEAPIClient

logger = logging.getLogger(__name__)


class PriceHistorySource(Protocol):
    """The price-history seam ``TechnicalService`` consumes (contract §3).

    Contract §3 binds the exact surface: one async method, adjusted price
    history for ``symbol`` over ``[start, end]`` as a pandas DataFrame.
    """

    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        """Adjusted OHLCV bars for ``symbol`` in ``[start, end]`` (contract §3)."""
        ...


class PriceHistoryAdapter:
    """``PriceHistorySource`` over the bawan market-data price-range router.

    Contract §3: delegates the whole ``[start, end]`` window to
    ``bawan/market_data/services/price_range.fetch_adjusted_range`` (router:
    ≤30-day spans → TWSE/TPEx monthly fetch with announcement-based
    factors; longer spans → yfinance bulk fetch with event-composed
    approximate factors; sync HTTP wrapped in ``asyncio.to_thread``) so
    that ``TechnicalService(market_data=...)`` works for any span. TW-only
    4-digit symbols; market detection and source switching live inside the
    router. See the module docstring for the adjusted-price equivalence
    caveat (impl-map Risks #2) and the cache-snapshot note.
    """

    def __init__(self, client: "TWSEAPIClient") -> None:
        """Bind the adapter to a ``TWSEAPIClient`` (contract §3: the adapter
        bridges the ported market-data layer, which is client-driven; callers
        typically pass ``TWSEAPIClient.get_instance()``, api_client.py:120)."""
        self._client = client

    async def get_price_history(self, symbol: str, start: date, end: date) -> pd.DataFrame:
        """Fetch backward-adjusted daily bars for ``symbol`` in ``[start, end]``.

        Implements contract §3 over the span router (long-range design
        §6.4-2): the window is handed to ``fetch_adjusted_range`` verbatim —
        the router decides between TWSE/TPEx monthly fetch (≤30-day spans)
        and yfinance (longer spans); the adapter no longer pre-routes by
        span length (single decision point, no source mixing). Still:

        - sync HTTP wrapped in ``asyncio.to_thread`` (contract §3);
        - frame built from ``result.adjusted`` (the backward-adjusted
          series), filtered to ``[start, end]`` (the router's TWSE path
          returns unfiltered monthly-fetch bars);
        - frame columns ``Open/High/Low/Close/Volume`` with a
          ``DatetimeIndex`` from bar dates, one row per trading day;
        - empty frame when no bars (also when the code trades on neither
          market, i.e. ``result.market == "unknown"``);
        - source-switch / yfinance notes are logged, not dropped: the
          DataFrame path has no notes channel (design Q5 decision); pure
          TWSE results stay silent to avoid per-request noise;
        - ``RangeUnavailableError`` (OTC without a path, fetch over the
          30s budget) propagates unchanged — translating it into a tool
          error is ``technical/price_tools.py``' job.
        """
        result = await asyncio.to_thread(
            fetch_adjusted_range, self._client, symbol, start, end
        )
        if result.notes:
            logger.info(
                "price_adapter：%s %s～%s 來源=%s；%s",
                symbol,
                start,
                end,
                result.source,
                "；".join(result.notes),
            )
        if not result.bars or result.market == "unknown":
            return _empty_frame()
        rows = [bar for bar in result.adjusted if start <= bar.day <= end]
        return _frame_from_bars(rows)


def _frame_from_bars(bars: list) -> pd.DataFrame:
    """One row per trading day: ``Open/High/Low/Close/Volume`` columns with a
    ``DatetimeIndex`` from bar dates (contract §3 frame contract)."""
    return pd.DataFrame(
        {
            "Open": [bar.open for bar in bars],
            "High": [bar.high for bar in bars],
            "Low": [bar.low for bar in bars],
            "Close": [bar.close for bar in bars],
            "Volume": [bar.volume for bar in bars],
        },
        index=pd.DatetimeIndex([bar.day for bar in bars]),
    )


def _empty_frame() -> pd.DataFrame:
    """The contract §3 "empty frame when no bars" case: same columns and
    index type, zero rows."""
    return _frame_from_bars([])
