"""T11 history-depth：移除 12 個月人为上限、有資料就回（T11）。

Specs:
- bawan.market-data.price-range.history-depth（跨度 >12 個月不再拒；yfinance 路徑回傳
  實際可得深度——個股 1990 年代、^TWII 自 1997-07-02；請求早於最早資料日 →
  既有資料＋範圍註記；完全無資料 → 既有「查無」錯誤）
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.6

範圍註記門檻：小缺口（休市/連假 ≤30 日）不觸發註記，避免節假日假陽性；
只有請求起點與最早可得資料日缺口 ≥ DEPTH_NOTE_MIN_GAP_DAYS 才標註。
"""

from __future__ import annotations

from datetime import date

import pytest

from bawan.market_data.services import price_range as pr
from bawan.market_data.services.price_range import RangeUnavailableError
from bawan.sources.ticker_map.store import TickerEntry
from bawan.sources.yfinance.daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
)

# 深度請求：1996～2026（跨 30 年）；fake 只回 2000 年代初期兩根 bar
_DEEP_START = date(1996, 1, 1)
_DEEP_END = date(2026, 12, 31)
_EARLY_DAY = date(2000, 1, 4)  # 2330 實際最早日（設計 §6.6 實測值）

_START = date(2026, 1, 1)
_END_31 = date(2026, 1, 31)  # span = 31 日 → yfinance（邊界）


class _FakeStore:
    """ticker_map 對照表樁（與 router/fallback 測試同模式）。"""

    def __init__(self, entries: dict[str, TickerEntry]) -> None:
        self._entries = entries

    def lookup_by_twse(self, code: str, sync_fn=None):
        return self._entries.get(code)

    def resolve_yf_symbol(self, code: str) -> str | list[str]:
        entry = self._entries.get(code)
        if entry is not None:
            return entry.yf_symbol
        return [f"{code}.TW", f"{code}.TWO"]


def _entry(code: str, market: str = "上市", yf: str | None = None) -> TickerEntry:
    return TickerEntry(
        company_name=f"{code}公司",
        twse_code=code,
        yf_symbol=yf or f"{code}.TW",
        market=market,
        origin="isin_sync",
    )


def _bars(first_day: date) -> RangeBars:
    """兩根 bar：first_day 與次日（固定還原參數）。"""
    return RangeBars(
        symbol="2330.TW",
        start=first_day,
        end=first_day,
        bars=[
            RangeBar(day=first_day, open=100.0, high=105.0, low=99.0, close=103.0, volume=3000.0),
            RangeBar(
                day=date(first_day.year, first_day.month, min(first_day.day + 1, 28)),
                open=103.0,
                high=108.0,
                low=102.0,
                close=106.0,
                volume=4000.0,
            ),
        ],
        adjustments=[1.0, 0.98],
        events=[],
        as_of=first_day,
    )


@pytest.fixture
def yf_script(monkeypatch):
    """攔截 yfinance 整段抓取：可設定回傳 RangeBars 或擲出例外；記錄呼叫參數。"""
    holder: dict = {"calls": [], "result": None}

    def fake_fetch_range(symbol, start, end, *, events_until=None):
        holder["calls"].append((symbol, start, end))
        result = holder["result"]
        if isinstance(result, Exception):
            raise result
        return result

    monkeypatch.setattr(pr, "fetch_range", fake_fetch_range)
    return holder


class TestDepthNote:
    def test_deep_request_returns_early_data_with_depth_note(
        self, yf_script
    ):
        """請求 1996 起、最早資料 2000-01-04：回傳既有資料＋範圍註記（不 clamp 請求）。"""
        yf_script["result"] = _bars(_EARLY_DAY)
        store = _FakeStore({"2330": _entry("2330", "上市")})

        result = pr.fetch_adjusted_range(
            object(), "2330", _DEEP_START, _DEEP_END, store=store
        )

        # 有資料就回：兩根 bar 都在、還原序列對應
        assert len(result.bars) == 2
        assert len(result.adjusted) == 2
        # fetch_range 收到完整請求窗口（無人为上限、無 clamp）
        assert yf_script["calls"][0] == ("2330.TW", _DEEP_START, _DEEP_END)
        # 範圍註記：起點早於最早可得資料日
        depth_notes = [n for n in result.notes if "最早可得資料日" in n]
        assert depth_notes, f"應有範圍註記，實際 notes={result.notes}"
        assert "2000-01-04" in depth_notes[0]

    def test_short_gap_no_depth_note(self, yf_script):
        """休市小缺口（1 日）不觸發範圍註記（避免連假/周末假陽性）。"""
        yf_script["result"] = _bars(date(2026, 1, 2))
        store = _FakeStore({"2330": _entry("2330", "上市")})

        result = pr.fetch_adjusted_range(
            object(), "2330", _START, _END_31, store=store
        )

        assert result.bars, "既有資料應回傳"
        assert not [n for n in result.notes if "最早可得資料日" in n]

    def test_full_coverage_no_depth_note(self, yf_script):
        """請求起點＝最早可得資料日：完整覆蓋、無範圍註記。"""
        yf_script["result"] = _bars(_EARLY_DAY)
        store = _FakeStore({"2330": _entry("2330", "上市")})

        result = pr.fetch_adjusted_range(
            object(), "2330", _EARLY_DAY, _DEEP_END, store=store
        )

        assert result.bars
        assert not [n for n in result.notes if "最早可得資料日" in n]


class TestNoDataContract:
    def test_deep_request_no_data_raises_existing_error(self, yf_script):
        """完全無資料 → 既有「查無」錯誤（興櫃無 TWSE 路徑，不偽造資料）。"""
        yf_script["result"] = EmptyRangeError("無資料")
        store = _FakeStore({"2330": _entry("2330", "興櫃")})

        with pytest.raises(RangeUnavailableError) as excinfo:
            pr.fetch_adjusted_range(
                object(), "2330", _DEEP_START, _DEEP_END, store=store
            )

        assert "查無" in str(excinfo.value)
        # 完整請求窗口仍送至 fetch_range（無人为上限）
        assert yf_script["calls"][0][:2] == ("2330.TW", _DEEP_START)
