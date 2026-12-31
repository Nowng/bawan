"""PriceHistoryAdapter contract tests (P2d contract §5 + long-range design
§6.4-2: fake span router that monkeypatches fetch_adjusted_range; no network).

Covers the contract §3 surface:

* DataFrame shape/columns contract (Open/High/Low/Close/Volume columns,
  DatetimeIndex of bar days, bars filtered to [start, end]);
* adjustment passthrough (the real ``adjust_bars`` math with a
  hand-computable factor);
* the empty-history case (unknown symbol -> empty frame, no adjustment);
* end-to-end acceptance by ``TechnicalService`` with one deterministic
  indicator computation (strictly increasing closes -> Wilder RSI 100.0).

Every expected value below is hand-computed (derivation in the comments) or
fixture-cited. The monkeypatched router stands in for the span router (the
adapter's seam moved with the T13 rewiring: the requested window reaches the
router verbatim; the router decides TWSE monthly vs yfinance); ``adjust_bars``
still runs for real (pure computation) inside the fake to produce the
adjusted series.
"""

from datetime import date

import pandas as pd
import pytest

from bawan.market_data.services.price_range import AdjustedRange
from bawan.market_data.services.price_series import LISTED, Bar, ExRightEvent, adjust_bars
from bawan.technical import price_adapter
from bawan.technical.price_adapter import PriceHistoryAdapter
from bawan.technical.service import TechnicalService

COLUMNS = ["Open", "High", "Low", "Close", "Volume"]


def _bar(day: date, o: float, h: float, lo: float, c: float, v: float = 1000.0) -> Bar:
    return Bar(day=day, open=o, high=h, low=lo, close=c, volume=v)


def _patch(monkeypatch, bars, events=(), router_calls=None):
    """Monkeypatch the adapter's router seam (no network).

    The fake stands in for the span router: it records the requested window
    verbatim and returns an ``AdjustedRange`` whose ``adjusted`` series is
    computed with the REAL ``adjust_bars`` (pure computation, as before).
    """

    def fake_range(client, code, start, end, **kwargs):
        if router_calls is not None:
            router_calls.append(
                {"client": client, "code": code, "start": start, "end": end}
            )
        return AdjustedRange(
            source="twse",
            market=LISTED,
            name="測試股",
            bars=list(bars),
            adjusted=adjust_bars(list(bars), list(events)),
            events=list(events),
            notes=[],
        )

    monkeypatch.setattr(price_adapter, "fetch_adjusted_range", fake_range)


async def test_frame_shape_columns_and_index(monkeypatch):
    bars = [
        _bar(date(2024, 1, 16), 10.0, 12.0, 9.0, 11.0),
        _bar(date(2024, 2, 1), 11.0, 13.0, 10.0, 12.5, v=2000.0),
        _bar(date(2024, 3, 8), 12.5, 14.0, 11.5, 13.0, v=3000.0),
    ]
    calls: list[dict] = []
    _patch(monkeypatch, bars, router_calls=calls)
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", date(2024, 1, 15), date(2024, 3, 10))

    assert list(frame.columns) == COLUMNS
    assert isinstance(frame.index, pd.DatetimeIndex)
    assert len(frame) == 3
    assert frame["Close"].tolist() == [11.0, 12.5, 13.0]
    assert frame["Volume"].tolist() == [1000.0, 2000.0, 3000.0]
    assert [ts.date() for ts in frame.index] == [
        date(2024, 1, 16),
        date(2024, 2, 1),
        date(2024, 3, 8),
    ]
    # The requested window reaches the router verbatim — span logic (monthly
    # chunking vs yfinance) lives inside the router, not the adapter
    # (long-range design §6.3/§6.4-2).
    assert calls == [
        {
            "client": "fake-client",
            "code": "2330",
            "start": date(2024, 1, 15),
            "end": date(2024, 3, 10),
        }
    ]


async def test_bars_are_filtered_to_the_requested_window(monkeypatch):
    bars = [
        _bar(date(2024, 1, 31), 1.0, 1.0, 1.0, 1.0),  # before start -> dropped
        _bar(date(2024, 2, 1), 2.0, 2.0, 2.0, 2.0),  # start day -> kept
        _bar(date(2024, 2, 29), 3.0, 3.0, 3.0, 3.0),  # end day -> kept
        _bar(date(2024, 3, 1), 4.0, 4.0, 4.0, 4.0),  # after end -> dropped
    ]
    _patch(monkeypatch, bars)
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", date(2024, 2, 1), date(2024, 2, 29))

    assert len(frame) == 2
    assert [ts.date() for ts in frame.index] == [date(2024, 2, 1), date(2024, 2, 29)]
    assert frame["Close"].tolist() == [2.0, 3.0]


async def test_adjustment_passthrough(monkeypatch):
    # Hand-computed factor: reference 57.2 / close_before 52.0 = 1.1.
    # adjust_bars scales every bar STRICTLY before the event day by the
    # factor (rounded to 4dp) and leaves the event-day bar untouched;
    # volume is never scaled.
    bars = [
        _bar(date(2024, 2, 1), 50.0, 55.0, 48.0, 50.0),
        _bar(date(2024, 2, 15), 52.0, 57.0, 50.0, 52.0, v=2000.0),
        _bar(date(2024, 2, 28), 60.0, 62.0, 58.0, 60.0, v=3000.0),
    ]
    event = ExRightEvent(
        day=date(2024, 2, 20), close_before=52.0, reference=57.2, kind="除息"
    )
    calls: list[dict] = []
    _patch(monkeypatch, bars, events=[event], router_calls=calls)
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", date(2024, 2, 1), date(2024, 2, 29))

    # 50.0 * 1.1 = 55.0; 52.0 * 1.1 = 57.2; event-day bar (02-28) unchanged.
    assert frame["Close"].tolist() == pytest.approx([55.0, 57.2, 60.0])
    assert frame["Open"].tolist() == pytest.approx([55.0, 57.2, 60.0])
    assert frame["High"].tolist() == pytest.approx([60.5, 62.7, 62.0])
    assert frame["Low"].tolist() == pytest.approx([52.8, 55.0, 58.0])
    assert frame["Volume"].tolist() == [1000.0, 2000.0, 3000.0]  # never scaled
    # The router saw the adapter's client and the requested window verbatim;
    # market detection moved inside the router (long-range design §6.4-2).
    assert calls == [
        {
            "client": "fake-client",
            "code": "2330",
            "start": date(2024, 2, 1),
            "end": date(2024, 2, 29),
        }
    ]


async def test_empty_history_returns_empty_frame(monkeypatch):
    calls: list[dict] = []
    # Unknown symbol: the router reports market "unknown" and no bars.
    def fake_range(client, code, start, end, **kwargs):
        calls.append({"code": code, "start": start, "end": end})
        return AdjustedRange(
            source="twse",
            market="unknown",
            name="",
            bars=[],
            adjusted=[],
            events=[],
            notes=[],
        )

    monkeypatch.setattr(price_adapter, "fetch_adjusted_range", fake_range)
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("9999", date(2024, 2, 1), date(2024, 2, 29))

    assert len(frame) == 0
    assert list(frame.columns) == COLUMNS
    assert isinstance(frame.index, pd.DatetimeIndex)
    # The router was consulted once with the window verbatim; empty history
    # yields the frame contract (no adjustment happens — the router owns
    # that decision internally now).
    assert calls == [
        {"code": "9999", "start": date(2024, 2, 1), "end": date(2024, 2, 29)}
    ]


async def test_service_accepts_adapter_end_to_end(monkeypatch):
    # Deterministic indicator: 30 business days ending today with strictly
    # increasing closes -> every diff is a gain, zero losses -> Wilder RSI
    # reads 100.0 on the last bar (hand-computable; verified against
    # frame_indicators.rsi on the installed pandas 3.1.2 stack).
    days = pd.date_range(end=pd.Timestamp(date.today()), periods=30, freq="B")
    closes = [float(i + 1) for i in range(30)]
    bars = [
        _bar(ts.date(), c - 0.5, c + 0.5, c - 1.0, c, v=1500.0)
        for ts, c in zip(days, closes, strict=True)
    ]
    _patch(monkeypatch, bars)
    adapter = PriceHistoryAdapter(client=object())

    result = await TechnicalService(adapter).get_rsi("2330")

    assert result.current == pytest.approx(100.0)
    assert result.signal == "overbought"  # 100.0 > settings.rsi_overbought (70)
    assert result.period == 14
