"""T8 跨度路由器 unit 測試。

Specs:
- bawan.market-data.price-range.span-routing（≤30 日 TWSE、>30 日 yfinance；跨度＝日曆日 end-start+1）
- bawan.market-data.price-range.adjusted-range-contract（AdjustedRange 欄位契約；market 不得為 None）
- bawan.market-data.price-range.no-source-mixing（來源整段切換、不混接；失敗不靜默降級）
"""

from __future__ import annotations

from datetime import date

import pytest

from bawan.market_data.services import price_range as pr
from bawan.market_data.services.price_series import Bar, ExRightEvent
from bawan.sources.ticker_map.store import TickerEntry
from bawan.sources.yfinance.daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
    RangeEvent,
)

_START = date(2026, 1, 1)
_END_20 = date(2026, 1, 20)  # span = 20 日 → TWSE
_END_30 = date(2026, 1, 30)  # span = 30 日 → TWSE（邊界）
_END_31 = date(2026, 1, 31)  # span = 31 日 → yfinance（邊界）

_TWSE_BARS = [
    Bar(day=date(2026, 1, 5), open=10.0, high=11.0, low=9.0, close=10.5, volume=1000.0),
    Bar(day=date(2026, 1, 6), open=10.5, high=11.5, low=10.0, close=11.0, volume=2000.0),
]
_TWSE_EVENTS = [
    ExRightEvent(day=date(2026, 1, 6), close_before=10.5, reference=10.0, kind="除息"),
]


class _FakeStore:
    """ticker_map 對照表樁：lookup 不觸發 freshness 守衛。"""

    def __init__(self, entries: dict[str, TickerEntry]) -> None:
        self._entries = entries
        self.lookup_calls: list[str] = []

    def lookup_by_twse(self, code: str, sync_fn=None):
        self.lookup_calls.append(code)
        return self._entries.get(code)

    def resolve_yf_symbol(self, code: str) -> str | list[str]:
        entry = self._entries.get(code)
        if entry is not None:
            return entry.yf_symbol
        return [f"{code}.TW", f"{code}.TWO"]


@pytest.fixture
def twse_monkeypatch(monkeypatch):
    """攔截 TWSE 月抓路徑；adjust_bars 用真函式（純計算）。"""
    calls: dict = {"daily": [], "exright": []}

    def fake_daily(client, code, months):
        calls["daily"].append((client, code, tuple(months)))
        return ("上市", "台積電", list(_TWSE_BARS))

    def fake_exright(client, market, code, start, end):
        calls["exright"].append((client, market, code, start, end))
        return list(_TWSE_EVENTS)

    monkeypatch.setattr(pr, "fetch_daily_bars", fake_daily)
    monkeypatch.setattr(pr, "fetch_exright_events", fake_exright)
    return calls


@pytest.fixture
def yf_monkeypatch(monkeypatch):
    """攔截 yfinance 整段抓取，記錄呼叫參數。"""
    calls: dict = {"range": []}

    def fake_fetch_range(symbol, start, end):
        calls["range"].append((symbol, start, end))
        return RangeBars(
            symbol=symbol,
            start=start,
            end=end,
            bars=[
                RangeBar(day=date(2026, 1, 2), open=100.0, high=105.0, low=99.0, close=103.0, volume=3000.0),
                RangeBar(day=date(2026, 1, 5), open=103.0, high=108.0, low=102.0, close=106.0, volume=4000.0),
            ],
            adjustments=[1.0, 0.98],
            events=[
                RangeEvent(
                    day=date(2026, 1, 5),
                    kind="除息",
                    close_before=103.0,
                    factor=0.98,
                    reference=100.94,
                ),
            ],
            as_of=date(2026, 1, 5),
        )

    monkeypatch.setattr(pr, "fetch_range", fake_fetch_range)
    return calls


def _entry(code: str, market: str = "上櫃", yf: str | None = None) -> TickerEntry:
    return TickerEntry(
        company_name=f"{code}公司",
        twse_code=code,
        yf_symbol=yf or f"{code}.TWO",
        market=market,
        origin="isin_sync",
    )


class TestSpanRouting:
    def test_short_span_routes_twse(self, twse_monkeypatch, yf_monkeypatch):
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_20)
        assert result.source == "twse"
        assert twse_monkeypatch["daily"], "TWSE 路徑應呼叫 fetch_daily_bars"
        assert not yf_monkeypatch["range"], "短跨度不得碰 yfinance"

    def test_boundary_30_days_routes_twse(self, twse_monkeypatch, yf_monkeypatch):
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_30)
        assert result.source == "twse"
        assert not yf_monkeypatch["range"]

    def test_boundary_31_days_routes_yfinance(self, twse_monkeypatch, yf_monkeypatch):
        result = pr.fetch_adjusted_range(
            object(), "2330", _START, _END_31, store=_FakeStore({"2330": _entry("2330", "上市")})
        )
        assert result.source == "yfinance"
        assert yf_monkeypatch["range"], ">30 日應走 yfinance"
        assert not twse_monkeypatch["daily"], "yfinance 路徑不得觸發 TWSE 月抓"

    def test_months_between_spans_calendar_months(self, twse_monkeypatch, yf_monkeypatch):
        pr.fetch_adjusted_range(
            object(), "2330", date(2026, 1, 15), date(2026, 2, 10)
        )  # span = 27 日
        assert twse_monkeypatch["daily"][0][2] == ((2026, 1), (2026, 2))

    def test_twse_path_uses_real_adjust_bars(self, twse_monkeypatch, yf_monkeypatch):
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_20)
        # 真 adjust_bars：01-06 之前的 bar 乘 factor（10.0/10.5＝0.9524）
        assert result.adjusted[0].close == pytest.approx(10.5 * (10.0 / 10.5), abs=1e-4)
        assert result.events == _TWSE_EVENTS


class TestAdjustedRangeContract:
    def test_yfinance_market_from_entry(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市")})
        result = pr.fetch_adjusted_range(
            object(), "2330", _START, _END_31, store=store
        )
        assert result.market == "上市"
        assert result.name == "2330公司"

    def test_unknown_code_market_is_unknown_literal(self, yf_monkeypatch):
        result = pr.fetch_adjusted_range(object(), "9999", _START, _END_31, store=_FakeStore({}))
        assert result.market == "unknown"
        assert result.market is not None

    def test_offmap_symbol_uses_first_candidate(self, yf_monkeypatch):
        pr.fetch_adjusted_range(object(), "9999", _START, _END_31, store=_FakeStore({}))
        assert yf_monkeypatch["range"][0][0] == "9999.TW"

    def test_onmap_symbol_uses_stored(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert yf_monkeypatch["range"][0][0] == "2330.TW"

    def test_events_converted_to_exright(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市")})
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert len(result.events) == 1
        event = result.events[0]
        assert isinstance(event, ExRightEvent)
        assert event.kind == "除息"
        assert event.close_before == 103.0
        assert event.reference == pytest.approx(100.94)
        assert event.factor == pytest.approx(100.94 / 103.0)

    def test_adjusted_bars_scaled_per_row(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市")})
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert result.adjusted[0].close == pytest.approx(103.0 * 1.0, abs=1e-4)
        assert result.adjusted[1].close == pytest.approx(106.0 * 0.98, abs=1e-4)
        assert len(result.adjusted) == len(result.bars)


class TestNoSourceMixing:
    def test_twse_path_bars_are_twse_objects(self, twse_monkeypatch, yf_monkeypatch):
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_20)
        assert result.bars == _TWSE_BARS
        assert result.notes == [] or all("TWSE" not in n for n in result.notes)

    def test_yfinance_path_bars_are_converted_range_bars(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市")})
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert [b.day for b in result.bars] == [date(2026, 1, 2), date(2026, 1, 5)]
        assert result.bars[0].volume == 3000.0

    def test_yfinance_failure_propagates_not_silent(self, monkeypatch):
        """T8 階段：yfinance 失敗直接上拋（recovery/fallback 為 T9），不得靜默降級。"""

        def boom(symbol, start, end):
            raise EmptyRangeError(f"{symbol} 無資料")

        monkeypatch.setattr(pr, "fetch_range", boom)
        store = _FakeStore({"2330": _entry("2330", "上市")})
        with pytest.raises(EmptyRangeError):
            pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)

    def test_yfinance_notes_mark_source(self, yf_monkeypatch):
        store = _FakeStore({"2330": _entry("2330", "上市")})
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert any("yfinance" in n for n in result.notes)
