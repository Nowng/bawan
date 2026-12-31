"""T12（spec bawan.technical.price-tools.longrange-routing）：price_tools 接線長 range router。

行為契約（design §6 Q1a/Q6a 裁決 m07266）：
- get_adjusted_price_history／get_technical_indicators 改呼 fetch_adjusted_range（router），
  不再直呼 fetch_daily_bars＋fetch_exright_events＋adjust_bars。
- parse_months 放寬：>12 個月不再拒（格式驗證保留）。
- 輸出加來源行（TWSE 或 yfinance）＋router notes 轉註。
- RangeUnavailableError → ToolError（含 note 轉註）；空 bars → 既有「查無」契約。
"""

from datetime import date, timedelta
from typing import Any

import pytest
from fastmcp.exceptions import ToolError

from bawan.market_data.services.price_range import AdjustedRange, RangeUnavailableError
from bawan.market_data.services.price_series import Bar, ExRightEvent
from bawan.platform.date_helper import taipei_today
from bawan.technical import price_tools


class _Registrar:
    """最小 registrar：擷取 register_tools 註冊的函式（price_tools 只用 keyword 形式）。"""

    def __init__(self) -> None:
        self.registered: dict[str, Any] = {}

    def tool(self, **kwargs: Any):
        def decorate(fn):
            self.registered[fn.__name__] = fn
            return fn

        return decorate


def _register() -> dict[str, Any]:
    reg = _Registrar()
    price_tools.register_tools(reg, object())  # client 只被儲存；router 已 patch，不會用到
    return reg.registered


def _patch(monkeypatch, outcome):
    """Patch router 記錄呼叫；同時封死舊路徑（direct fetch_daily_bars）让 RED 失敗干净。"""
    calls: list[tuple[str, date, date]] = []

    def fake_range(client, code, start, end, **kwargs):
        calls.append((code, start, end))
        if isinstance(outcome, Exception):
            raise outcome
        return outcome

    monkeypatch.setattr(price_tools, "fetch_adjusted_range", fake_range, raising=False)

    def forbidden_bars(client, code, months):
        raise AssertionError("直呼 fetch_daily_bars——router 未接線")

    monkeypatch.setattr(price_tools, "fetch_daily_bars", forbidden_bars, raising=False)
    return calls


def _bars(start: date, count: int, *, close: float) -> list[Bar]:
    return [
        Bar(day=start + timedelta(days=i), open=close, high=close + 1.0, low=close - 1.0,
            close=close, volume=1000.0)
        for i in range(count)
    ]


def _range(bars, *, source, market="上市", name="台積電", adjusted=None, events=(), notes=()):
    return AdjustedRange(
        source=source, market=market, name=name, bars=bars,
        adjusted=list(adjusted) if adjusted is not None else list(bars),
        events=list(events), notes=list(notes),
    )


def _text(result) -> str:
    return result.content[0].text


YAHOO_NOTES = [
    "來源：yfinance（2330.TW，跨度 1095 日）",
    "調整因子為事件合成之近似值（非 TWSE 公告參考價），"
    "與 TWSE 復權因子存在來源差異，未做等價性校正",
]


def test_long_range_goes_through_router_without_cap(monkeypatch):
    """36 個月（>12）不再被拒；起訖日換算正確；輸出含 yfinance 來源行＋notes。"""
    bars = _bars(date(2023, 1, 3), 40, close=100.0)
    calls = _patch(monkeypatch, _range(bars, source="yfinance", notes=YAHOO_NOTES))
    tools = _register()

    result = tools["get_adjusted_price_history"](code="2330", start_month="202301", end_month="202512")

    assert calls == [("2330", date(2023, 1, 1), date(2025, 12, 31))]
    text = _text(result)
    assert "資料來源: yfinance" in text
    assert "跨度 1095 日" in text  # router notes 轉註
    assert "近似值" in text
    assert len(result.structured_content["bars"]) == 40


def test_default_range_is_last_three_months_through_router(monkeypatch):
    """預設（無月份）→ 最近 3 個日曆月：end＝台北今日、start＝两个月前首日。"""
    bars = _bars(date(2025, 10, 1), 20, close=50.0)
    calls = _patch(monkeypatch, _range(bars, source="twse"))
    tools = _register()

    result = tools["get_adjusted_price_history"](code="2330")

    assert len(calls) == 1
    code, start, end = calls[0]
    today = taipei_today().date()
    assert code == "2330"
    assert end == today
    assert start.day == 1
    assert (today.year * 12 + today.month) - (start.year * 12 + start.month) == 2
    assert "資料來源: TWSE" in _text(result)


def test_exright_events_flow_into_adjustments_and_text(monkeypatch):
    """router events → Adjustment（含 factor property）＋文字「還原事件」行。"""
    bars = _bars(date(2024, 1, 2), 10, close=550.0)
    events = [ExRightEvent(day=date(2024, 6, 14), close_before=550.0, reference=530.0, kind="除息")]
    calls = _patch(monkeypatch, _range(bars, source="twse", events=events))
    tools = _register()

    result = tools["get_adjusted_price_history"](code="2330", start_month="202401", end_month="202412")

    assert calls  # router 被呼
    adjustments = result.structured_content["adjustments"]
    assert len(adjustments) == 1
    assert adjustments[0]["day"] == "2024-06-14"
    assert adjustments[0]["kind"] == "除息"
    assert adjustments[0]["close_before"] == 550.0
    assert adjustments[0]["reference"] == 530.0
    assert adjustments[0]["factor"] == pytest.approx(530.0 / 550.0)
    assert "還原事件" in _text(result)


def test_range_unavailable_becomes_tool_error_with_note(monkeypatch):
    """RangeUnavailableError → ToolError，message 含 note 轉註（興櫃無 fallback 語意）。"""
    exc = RangeUnavailableError(
        "查無 2330 在 2025-01～2025-12 的日線資料（興櫃標的無 TWSE 月抓路徑）",
        note="興櫃無 TWSE 月抓路徑；yfinance 失敗亦不執行 fallback，不偽造資料",
    )
    calls = _patch(monkeypatch, exc)
    tools = _register()

    with pytest.raises(ToolError) as excinfo:
        tools["get_adjusted_price_history"](code="2330", start_month="202501", end_month="202512")

    assert calls
    assert "興櫃" in str(excinfo.value)
    assert "不偽造資料" in str(excinfo.value)


def test_empty_range_becomes_query_error(monkeypatch):
    """空 bars（TWSE 查無）→ 既有「查無」ToolError 契約。"""
    calls = _patch(monkeypatch, _range([], source="twse", market="unknown", name=""))
    tools = _register()

    with pytest.raises(ToolError) as excinfo:
        tools["get_adjusted_price_history"](code="2330", start_month="202501", end_month="202512")

    assert calls
    assert "查無" in str(excinfo.value)


def test_indicators_go_through_router_and_use_adjusted_series(monkeypatch):
    """Q6a：get_technical_indicators 同走 router；adjusted=True 用還原序列、False 用原始序列。"""
    start = date(2025, 1, 2)
    raw = _bars(start, 40, close=100.0)
    adj = _bars(start, 40, close=90.0)
    calls = _patch(monkeypatch, _range(raw, source="yfinance", adjusted=adj,
                                       notes=["來源：yfinance（2330.TW，跨度 213 日）"]))
    tools = _register()

    result = tools["get_technical_indicators"](code="2330", adjusted=True, days=5)

    assert len(calls) == 1
    code, s, end = calls[0]
    today = taipei_today().date()
    assert code == "2330"
    assert end == today
    assert (today.year * 12 + today.month) - (s.year * 12 + s.month) == 6  # INDICATOR_MONTHS=7
    assert result.structured_content["days"][-1]["close"] == pytest.approx(90.0)  # 還原序列，非 raw 100
    assert "資料來源" in _text(result)

    calls.clear()
    result_raw = tools["get_technical_indicators"](code="2330", adjusted=False, days=5)
    assert result_raw.structured_content["days"][-1]["close"] == pytest.approx(100.0)
