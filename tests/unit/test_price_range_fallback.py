"""T9 路由器失敗處理 unit 測試：suffix recovery ＋ capped fallback。

Specs:
- bawan.market-data.price-range.suffix-recovery（另一 suffix 重試一次→TWSE fallback→標註來源切換；
  興櫃無 TWSE 路徑→回「查無資料」錯誤、不偽造資料）
- bawan.market-data.price-range.capped-fallback（估算跨度月數×1.31s＞30s→不執行 fallback、
  直接回錯誤＋note）
"""

from __future__ import annotations

from datetime import date

import pytest

from bawan.market_data.services import price_range as pr
from bawan.market_data.services.price_range import RangeUnavailableError
from bawan.market_data.services.price_series import Bar
from bawan.sources.ticker_map.store import TickerEntry
from bawan.sources.yfinance.daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
    RangeEvent,
    RangeFetchError,
)

_START = date(2026, 1, 1)
_END_31 = date(2026, 1, 31)  # span 31 日 → yfinance 路徑
# 23 個日曆月（2025-01～2026-11）：23×1.31=30.13s ＞ 30s 上限 → capped
_CAP_START = date(2025, 1, 15)
_CAP_END = date(2026, 11, 14)
# 22 個日曆月（2025-02～2026-11）：22×1.31=28.82s ≤ 30s → 允許 fallback
_OK_START = date(2025, 2, 1)
_OK_END = date(2026, 11, 30)

_TWSE_BAR = Bar(day=date(2026, 1, 5), open=10.0, high=11.0, low=9.0, close=10.5, volume=1000.0)


class _FakeStore:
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


def _ok_span(symbol: str, start: date, end: date) -> RangeBars:
    return RangeBars(
        symbol=symbol,
        start=start,
        end=end,
        bars=[RangeBar(day=date(2026, 1, 2), open=100.0, high=105.0, low=99.0, close=103.0, volume=3000.0)],
        adjustments=[1.0],
        events=[RangeEvent(day=date(2026, 1, 2), kind="除息", close_before=103.0, factor=0.98, reference=100.94)],
        as_of=date(2026, 1, 2),
    )


@pytest.fixture
def scripted_range(monkeypatch):
    """依脚本決定 fetch_range 每次呼叫的結果（Exception→擲出、RangeBars→回傳）。"""
    holder: dict = {"script": [], "calls": []}

    def fake(symbol, start, end, *, events_until=None):
        holder["calls"].append(symbol)
        item = holder["script"].pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    monkeypatch.setattr(pr, "fetch_range", fake)
    return holder


@pytest.fixture
def twse_calls(monkeypatch):
    """攔截 TWSE 月抓路徑（記錄呼叫；預設回上市一筆 bar）。"""
    holder: dict = {"daily": [], "exright": [], "result": ("上市", "台積電", [_TWSE_BAR])}

    def fake_daily(client, code, months):
        holder["daily"].append((client, code, tuple(months)))
        return holder["result"]

    def fake_exright(client, market, code, start, end):
        holder["exright"].append((client, market, code, start, end))
        return []

    monkeypatch.setattr(pr, "fetch_daily_bars", fake_daily)
    monkeypatch.setattr(pr, "fetch_exright_events", fake_exright)
    return holder


class TestSuffixRecovery:
    def test_primary_fails_other_suffix_succeeds(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [EmptyRangeError("2330.TW 無資料"), _ok_span("2330.TWO", _START, _END_31)]
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert result.source == "yfinance"
        assert scripted_range["calls"] == ["2330.TW", "2330.TWO"]
        assert not twse_calls["daily"], "suffix recovery 成功不得觸發 TWSE fallback"

    def test_otc_primary_recovers_to_other_suffix(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上櫃", yf="2330.TWO")})
        scripted_range["script"] = [EmptyRangeError("x"), _ok_span("2330.TW", _START, _END_31)]
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert result.source == "yfinance"
        assert scripted_range["calls"] == ["2330.TWO", "2330.TW"]

    def test_offmap_tries_both_candidates(self, scripted_range, twse_calls):
        scripted_range["script"] = [EmptyRangeError("x"), _ok_span("9999.TWO", _START, _END_31)]
        result = pr.fetch_adjusted_range(object(), "9999", _START, _END_31, store=_FakeStore({}))
        assert result.source == "yfinance"
        assert scripted_range["calls"] == ["9999.TW", "9999.TWO"]

    def test_primary_success_no_retry(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [_ok_span("2330.TW", _START, _END_31)]
        pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert scripted_range["calls"] == ["2330.TW"]

    def test_range_fetch_error_also_triggers_recovery(self, scripted_range, twse_calls):
        """上游例外（RangeFetchError）與空結果（EmptyRangeError）同等待遇。"""
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [RangeFetchError("upstream 5xx"), _ok_span("2330.TWO", _START, _END_31)]
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert result.source == "yfinance"
        assert len(scripted_range["calls"]) == 2


class TestTwseFallback:
    def test_both_suffixes_fail_falls_back_to_twse(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [EmptyRangeError("x"), EmptyRangeError("y")]
        result = pr.fetch_adjusted_range(object(), "2330", _START, _END_31, store=store)
        assert result.source == "twse"
        assert twse_calls["daily"], "兩個 suffix 都失敗應 fallback TWSE 月抓"
        assert any("yfinance" in n and ("TWSE" in n or "月抓" in n or "切換" in n) for n in result.notes), \
            f"fallback 成功須標註來源切換：{result.notes}"

    def test_offmap_fallback_when_twse_finds_nothing(self, scripted_range, twse_calls):
        """對照表未命中＋TWSE 也查無：回空結果（market=unknown），不偽造資料。"""
        twse_calls["result"] = (None, "", [])
        scripted_range["script"] = [EmptyRangeError("x"), EmptyRangeError("y")]
        result = pr.fetch_adjusted_range(object(), "9999", _START, _END_31, store=_FakeStore({}))
        assert result.source == "twse"
        assert result.market == "unknown"
        assert result.bars == []


class TestEmergingMarket:
    def test_emerging_entry_failure_raises_lookup_error(self, scripted_range, twse_calls):
        """興櫃無 TWSE 月抓路徑：yfinance 失敗→查無錯誤、不執行 fallback、不偽造資料。"""
        store = _FakeStore({"6999": _entry("6999", "興櫃", yf="6999.TWO")})
        scripted_range["script"] = [EmptyRangeError("x"), EmptyRangeError("y")]
        with pytest.raises(RangeUnavailableError) as exc_info:
            pr.fetch_adjusted_range(object(), "6999", _START, _END_31, store=store)
        assert "查無" in str(exc_info.value)
        assert exc_info.value.note, "錯誤須附 note 說明不 fallback 原因"
        assert not twse_calls["daily"], "興櫃不得嘗試 TWSE fallback"


class TestCappedFallback:
    def test_23_months_exceeds_budget_raises(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [EmptyRangeError("x"), EmptyRangeError("y")]
        with pytest.raises(RangeUnavailableError) as exc_info:
            pr.fetch_adjusted_range(object(), "2330", _CAP_START, _CAP_END, store=store)
        assert not twse_calls["daily"], "超過時間上限不得執行 fallback"
        assert "30" in exc_info.value.note or "上限" in exc_info.value.note
        assert isinstance(exc_info.value.__cause__, EmptyRangeError)

    def test_22_months_within_budget_falls_back(self, scripted_range, twse_calls):
        store = _FakeStore({"2330": _entry("2330", "上市", yf="2330.TW")})
        scripted_range["script"] = [EmptyRangeError("x"), EmptyRangeError("y")]
        result = pr.fetch_adjusted_range(object(), "2330", _OK_START, _OK_END, store=store)
        assert result.source == "twse"
        assert len(twse_calls["daily"]) == 1
        assert len(twse_calls["daily"][0][2]) == 22, "fallback 須覆蓋全部 22 個月"
