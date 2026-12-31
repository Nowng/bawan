"""T10 tests：yfinance 路徑「還原至今天」語意——事件窗口延長＋slice 回 [start,end]＋近似標註。

Specs: bawan.market-data.price-range.adjusted-semantics
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.5

實測驗證（spec 要求「實作時須實測」，2026-12-30 probe）：
2330.TW 全窗 vs 短窗抓取，逐列 R=AdjClose/Close 比對 max |ΔR| = 2.4e-7
≪ 最后事件因子 0.0032 → Yahoo AdjClose 以【最新資料日】為基準（非 range 末日），
raw × R 天然「還原至今天」；延長抓取（events_until）的目的是覆蓋事件窗口
（首 bar→今日，與 TWSE 路徑 fetch_exright_events(..., taipei_today()) 對齊），
不改變因子值。

Mock 边界：與 test_yfinance_range_fetch 相同——sys.modules["yfinance"] 替換為
fake Ticker（conftest block_network 保證無真實網路）；fake history 以 [start, end)
過濾列模擬 yfinance 的 exclusive end 語意。Router 層 monkeypatch pr.fetch_range。
"""

from __future__ import annotations

import sys
from datetime import date, timedelta
from types import ModuleType

import pandas as pd
import pytest

from bawan.market_data.services import price_range as pr
from bawan.platform.date_helper import taipei_today
from bawan.sources.yfinance.daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
    fetch_range,
)

START = date(2024, 1, 2)
END = date(2024, 1, 5)
TODAY = date(2024, 3, 1)  # fake 世界的「今天」（> END）


def make_extended_df() -> pd.DataFrame:
    """兩個事件：01-04 除息 2.0（因子 0.98）＋ 02-01 除息 1.5（因子 0.985，超出 END）。

    AdjClose 以最新資料日為基準：R_d = d 之後所有事件因子的乘積。
    - 01-02/01-03（事件1前）：R = 0.98 × 0.985 = 0.9653
    - 01-04（事件1日）/01-05/01-31（事件間）：R = 0.985
    - 02-01（事件2日）：R = 1.0

    事件1因子 = R(01-03)/R(01-04) = 0.9653/0.985 = 0.98，close_before = 102，reference = 99.96
    事件2因子 = R(01-31)/R(02-01) = 0.985/1.0 = 0.985，close_before = 108，reference = 106.38
    """
    idx = pd.to_datetime(
        ["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05", "2024-01-31", "2024-02-01"]
    )
    closes = [101.0, 102.0, 103.0, 104.0, 108.0, 110.0]
    ratios = [0.98 * 0.985, 0.98 * 0.985, 0.985, 0.985, 0.985, 1.0]
    return pd.DataFrame(
        {
            "Open": closes,
            "High": closes,
            "Low": closes,
            "Close": closes,
            "Adj Close": [c * r for c, r in zip(closes, ratios, strict=True)],
            "Volume": [1000.0] * 6,
            "Dividends": [0.0, 0.0, 2.0, 0.0, 0.0, 1.5],
            "Stock Splits": [0.0] * 6,
        },
        index=idx,
    )


@pytest.fixture
def fake_yf(monkeypatch):
    """sys.modules["yfinance"] → fake Ticker；history 以 [start, end) 過濾列。"""
    holder: dict = {"df": None, "calls": {}}

    class FakeTicker:
        def __init__(self, symbol):
            holder["calls"]["symbol"] = symbol

        def history(self, start=None, end=None, **kwargs):
            holder["calls"].update(start=start, end=end, **kwargs)
            df = make_extended_df() if holder["df"] is None else holder["df"]
            if df is None or len(df) == 0:
                return df
            mask = (df.index.date >= start) & (df.index.date < end)
            return df.loc[mask]

    fake = ModuleType("yfinance")
    fake.Ticker = FakeTicker
    monkeypatch.setitem(sys.modules, "yfinance", fake)
    return holder


class TestEventsUntilExtension:
    def test_history_called_with_extended_end(self, fake_yf):
        fetch_range("2330.TW", START, END, events_until=TODAY)
        calls = fake_yf["calls"]
        assert calls["start"] == START
        assert calls["end"] == TODAY + timedelta(days=1)  # 延長至 events_until（exclusive +1）
        assert calls["interval"] == "1d"
        assert calls["auto_adjust"] is False

    def test_bars_and_adjustments_sliced_to_requested_range(self, fake_yf):
        result = fetch_range("2330.TW", START, END, events_until=TODAY)
        assert result.start == START
        assert result.end == END  # 契約範圍＝請求末日（非 events_until）
        assert [b.day for b in result.bars] == [
            START,
            date(2024, 1, 3),
            date(2024, 1, 4),
            date(2024, 1, 5),
        ]
        assert len(result.adjustments) == len(result.bars)  # 因子序列同步 slice
        assert result.adjustments[0] == pytest.approx(0.98 * 0.985)
        assert result.adjustments[-1] == pytest.approx(0.985)

    def test_events_not_sliced_beyond_end(self, fake_yf):
        result = fetch_range("2330.TW", START, END, events_until=TODAY)
        # 事件窗口延長至「今天」：超出 END 的事件保留（與 TWSE 路徑對齊）
        assert [ev.day for ev in result.events] == [date(2024, 1, 4), date(2024, 2, 1)]

    def test_beyond_end_event_factor_from_extended_window(self, fake_yf):
        result = fetch_range("2330.TW", START, END, events_until=TODAY)
        # 超出 END 的事件：因子合成使用延長窗口内的列（01-31 在 slice 外仍參與）
        ev = result.events[-1]
        assert ev.kind == "除息"
        assert ev.close_before == 108.0
        assert ev.factor == pytest.approx(0.985)
        assert ev.reference == pytest.approx(106.38)
        # 窗口内事件合成不受延長影響
        first = result.events[0]
        assert first.kind == "除息"
        assert first.close_before == 102.0
        assert first.factor == pytest.approx(0.98)
        assert first.reference == pytest.approx(99.96)

    def test_no_extension_when_events_until_not_later(self, fake_yf):
        plain = fetch_range("2330.TW", START, END)
        capped = fetch_range("2330.TW", START, END, events_until=END)
        # events_until <= end → 不延長，行為與未指定完全一致
        assert fake_yf["calls"]["end"] == END + timedelta(days=1)
        assert capped.bars == plain.bars
        assert capped.adjustments == plain.adjustments
        assert capped.events == plain.events
        assert capped.end == END
        # fake 過濾下 02-01 列不在窗口 → 僅窗口內一個事件
        assert [ev.day for ev in capped.events] == [date(2024, 1, 4)]

    def test_empty_after_slice_raises(self, fake_yf):
        # 整份 frame 都在 END 之後（請求區間落於休市缺口）：抓取非空但 slice 後為空
        # → 不得靜默回空（spec：禁止 silent empty）
        fake_yf["df"] = make_extended_df().iloc[4:]  # 仅 01-31、02-01
        with pytest.raises(EmptyRangeError):
            fetch_range("2330.TW", START, END, events_until=TODAY)


_LONG_START = date(2026, 1, 1)
_LONG_END = date(2026, 2, 15)  # span = 46 日 > 30 → yfinance 路徑


class _StubStore:
    """router 樁：resolve 回單一 yf symbol、lookup 不認識（market unknown 不影響）。"""

    def lookup_by_twse(self, code, sync_fn=None):
        return None

    def resolve_yf_symbol(self, code):
        return f"{code}.TW"


def _stub_span(symbol: str, start: date, end: date) -> RangeBars:
    return RangeBars(
        symbol=symbol,
        start=start,
        end=end,
        bars=[RangeBar(day=start, open=100.0, high=105.0, low=99.0, close=103.0, volume=1000.0)],
        adjustments=[1.0],
        events=[],
        as_of=date.today(),
    )


class TestRouterEventsUntil:
    def test_router_passes_taipei_today_as_events_until(self, monkeypatch):
        captured: dict = {}

        def fake(symbol, start, end, *, events_until=None):
            captured["symbol"] = symbol
            captured["span"] = (start, end)
            captured["events_until"] = events_until
            return _stub_span(symbol, start, end)

        monkeypatch.setattr(pr, "fetch_range", fake)
        result = pr.fetch_adjusted_range(
            object(), "2330", _LONG_START, _LONG_END, store=_StubStore()
        )
        assert result.source == "yfinance"
        assert captured["events_until"] == taipei_today().date()
        assert captured["span"] == (_LONG_START, _LONG_END)

    def test_yfinance_notes_mark_approximation_and_source_difference(self, monkeypatch):
        def fake(symbol, start, end, *, events_until=None):
            return _stub_span(symbol, start, end)

        monkeypatch.setattr(pr, "fetch_range", fake)
        result = pr.fetch_adjusted_range(
            object(), "2330", _LONG_START, _LONG_END, store=_StubStore()
        )
        joined = "".join(result.notes)
        assert "近似" in joined  # 調整因子為近似值（事件合成、非 TWSE 公告參考價）
        assert "差異" in joined  # 與 TWSE 復權因子之來源差異說明（未做等價性校正）
        assert any("yfinance" in n for n in result.notes)  # 既有來源標註保留
