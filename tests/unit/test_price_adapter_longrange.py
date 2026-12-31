"""T13：PriceHistoryAdapter 接線跨度路由器（price_range）的長區間行為測試。

Spec: bawan.technical.price-adapter.longrange-routing
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.4-2、§6.5、§7

接線後 adapter 不再自組 fetch_daily_bars→fetch_exright_events→adjust_bars，
而是整段委派 ``fetch_adjusted_range``（router 內部決定 TWSE 月抓／yfinance）：

* 請求窗口（client/code/start/end）逐字傳給 router——跨度邏輯歸 router（no-source-mixing）；
* frame 以 ``result.adjusted``（還原序列）構築，非 raw；
* router TWSE 路徑回未過濾 bars → adapter 仍过滤至 [start, end]（contract §3 窗口契約）；
* 查無（market="unknown" 或無 bars）→ 空 frame（欄位／索引型別不變）；
* 來源切換／yfinance 註記：DataFrame 路徑無 notes 通道（r2 Q5 自決）→ 以 log 記錄；
  純 TWSE（notes 空）不 log，避免噪訊；
* RangeUnavailableError 原樣 propagates（note 保留；tool 層才負責轉譯——cf price_tools）。

邊界一律 monkeypatch ``price_adapter.fetch_adjusted_range``（無網路；autouse 禁網契約
tests/conftest.py 仍在）。期望值皆手算或 fixture 引用。
"""

import logging
from datetime import date

import pandas as pd
import pytest

from bawan.market_data.services.price_range import (
    AdjustedRange,
    RangeUnavailableError,
)
from bawan.market_data.services.price_series import LISTED, Bar
from bawan.technical import price_adapter
from bawan.technical.price_adapter import PriceHistoryAdapter
from bawan.technical.service import TechnicalService

COLUMNS = ["Open", "High", "Low", "Close", "Volume"]
LOGGER_NAME = "bawan.technical.price_adapter"


def _bar(day: date, c: float, v: float = 1000.0) -> Bar:
    return Bar(day=day, open=c, high=c + 1.0, low=c - 1.0, close=c, volume=v)


def _patch_router(monkeypatch, result=None, *, error=None, calls=None):
    """Monkeypatch adapter 的 router seam（fetch_adjusted_range）。

    ``calls`` 給定時記錄每次呼叫的 (client, code, start, end)；``error`` 給定時擲出。
    """

    def fake_range(client, code, start, end, **kwargs):
        if calls is not None:
            calls.append({"client": client, "code": code, "start": start, "end": end})
        if error is not None:
            raise error
        return result

    monkeypatch.setattr(price_adapter, "fetch_adjusted_range", fake_range)


async def test_long_span_delegates_window_verbatim_to_router(monkeypatch):
    # Path B 修復場景：service 預設 365 日回看——adapter 不再自組月份清單，
    # 整段窗口逐字交 router（跨度決策歸 router，design §6.3/§6.4-2）。
    start, end = date(2025, 1, 1), date(2025, 12, 31)  # 跨度 365 日 > 30
    raw = [
        _bar(date(2025, 6, 2), 100.0),
        _bar(date(2025, 6, 3), 200.0),
        _bar(date(2025, 6, 4), 300.0),
    ]
    # 還原序列與 raw 不同（假設 0.9 因子）：frame 必須用 adjusted、非 raw。
    adjusted = [
        _bar(date(2025, 6, 2), 90.0),
        _bar(date(2025, 6, 3), 180.0),
        _bar(date(2025, 6, 4), 270.0),
    ]
    calls: list[dict] = []
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="yfinance",
            market=LISTED,
            name="台積電",
            bars=raw,
            adjusted=adjusted,
            events=[],
            notes=["來源：yfinance（2330.TW，跨度 365 日）"],
        ),
        calls=calls,
    )
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", start, end)

    assert calls == [
        {"client": "fake-client", "code": "2330", "start": start, "end": end}
    ]
    assert list(frame.columns) == COLUMNS
    assert isinstance(frame.index, pd.DatetimeIndex)
    assert frame["Close"].tolist() == [90.0, 180.0, 270.0]  # adjusted、非 raw
    assert [ts.date() for ts in frame.index] == [
        date(2025, 6, 2),
        date(2025, 6, 3),
        date(2025, 6, 4),
    ]


async def test_short_span_also_delegates_to_router(monkeypatch):
    # adapter 不預路由：短跨度同样整段交 router（路由器內部走 TWSE 月抓）。
    # 單一決策點＝no-source-mixing（design §6.3）。
    calls: list[dict] = []
    bars = [_bar(date(2025, 3, 3), 50.0)]
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="twse",
            market=LISTED,
            name="測試股",
            bars=bars,
            adjusted=bars,
            events=[],
            notes=[],
        ),
        calls=calls,
    )
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", date(2025, 3, 1), date(2025, 3, 10))

    assert len(calls) == 1
    assert calls[0] == {
        "client": "fake-client",
        "code": "2330",
        "start": date(2025, 3, 1),
        "end": date(2025, 3, 10),
    }
    assert frame["Close"].tolist() == [50.0]


async def test_router_bars_filtered_to_requested_window(monkeypatch):
    # router TWSE 路徑回未過濾 bars（月抓全量）→ adapter 仍須过滤至 [start, end]
    # （contract §3 窗口契約在新 seam 下維持）。
    start, end = date(2025, 3, 1), date(2025, 3, 31)
    bars = [
        _bar(date(2025, 2, 28), 1.0),  # 窗前 → dropped
        _bar(date(2025, 3, 1), 2.0),  # start 日 → kept
        _bar(date(2025, 3, 31), 3.0),  # end 日 → kept
        _bar(date(2025, 4, 1), 4.0),  # 窗後 → dropped
    ]
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="twse",
            market=LISTED,
            name="測試股",
            bars=bars,
            adjusted=bars,
            events=[],
            notes=[],
        ),
    )
    adapter = PriceHistoryAdapter(client="fake-client")

    frame = await adapter.get_price_history("2330", start, end)

    assert len(frame) == 2
    assert [ts.date() for ts in frame.index] == [date(2025, 3, 1), date(2025, 3, 31)]
    assert frame["Close"].tolist() == [2.0, 3.0]


async def test_unknown_market_or_empty_bars_returns_empty_frame(monkeypatch):
    adapter = PriceHistoryAdapter(client="fake-client")

    # 查無標的：router 以 market="unknown" 字面量表達（adjusted-range-contract）。
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="twse",
            market="unknown",
            name="",
            bars=[],
            adjusted=[],
            events=[],
            notes=[],
        ),
    )
    frame = await adapter.get_price_history("9999", date(2025, 3, 1), date(2025, 3, 31))
    assert len(frame) == 0
    assert list(frame.columns) == COLUMNS
    assert isinstance(frame.index, pd.DatetimeIndex)

    # 有市場但無 bars：同樣空 frame（contract §3）。
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="yfinance",
            market=LISTED,
            name="測試股",
            bars=[],
            adjusted=[],
            events=[],
            notes=["來源：yfinance（9999.TW，跨度 31 日）"],
        ),
    )
    frame = await adapter.get_price_history("9999", date(2025, 3, 1), date(2025, 3, 31))
    assert len(frame) == 0
    assert list(frame.columns) == COLUMNS


async def test_source_switch_and_yfinance_notes_logged(monkeypatch, caplog):
    # r2 Q5 自決：DataFrame 路徑無 notes 通道 → 來源切換／yfinance 註記以 log 記錄。
    bars = [_bar(date(2025, 6, 2), 90.0), _bar(date(2025, 6, 3), 91.0)]
    fallback = AdjustedRange(
        source="twse",
        market=LISTED,
        name="台積電",
        bars=bars,
        adjusted=bars,
        events=[],
        notes=["來源切換：yfinance 失敗，改用 TWSE 月抓"],
    )
    yfinance = AdjustedRange(
        source="yfinance",
        market=LISTED,
        name="台積電",
        bars=bars,
        adjusted=bars,
        events=[],
        notes=[
            "來源：yfinance（2330.TW，跨度 31 日）",
            "調整因子為事件合成之近似值（非 TWSE 公告參考價），"
            "與 TWSE 復權因子存在來源差異，未做等價性校正",
        ],
    )
    adapter = PriceHistoryAdapter(client="fake-client")

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        _patch_router(monkeypatch, result=fallback)
        await adapter.get_price_history("2330", date(2025, 6, 1), date(2025, 6, 30))
        records = [r for r in caplog.records if r.name == LOGGER_NAME]
        assert len(records) == 1
        assert "來源切換" in records[0].getMessage()
        assert "yfinance" in records[0].getMessage()
        assert "2330" in records[0].getMessage()

        caplog.clear()
        _patch_router(monkeypatch, result=yfinance)
        await adapter.get_price_history("2330", date(2025, 6, 1), date(2025, 6, 30))
        records = [r for r in caplog.records if r.name == LOGGER_NAME]
        assert len(records) == 1
        assert "yfinance" in records[0].getMessage()


async def test_pure_twse_result_not_logged(monkeypatch, caplog):
    # 純 TWSE（router notes 空）→ 不 log（避免每请求噪訊）；僅切換／跨源時記錄。
    bars = [_bar(date(2025, 6, 2), 90.0)]
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="twse",
            market=LISTED,
            name="測試股",
            bars=bars,
            adjusted=bars,
            events=[],
            notes=[],
        ),
    )
    adapter = PriceHistoryAdapter(client="fake-client")

    with caplog.at_level(logging.INFO, logger=LOGGER_NAME):
        await adapter.get_price_history("2330", date(2025, 6, 1), date(2025, 6, 30))

    assert [r for r in caplog.records if r.name == LOGGER_NAME] == []


async def test_range_unavailable_propagates_with_note(monkeypatch):
    # 興櫃無路徑／超時上限：router 擲 RangeUnavailableError → adapter 原样 propagates
    # （note 保留；轉譯成 tool 層錯誤是 price_tools 的責任，cf T12）。
    error = RangeUnavailableError(
        "查無 9999 在 2025-06～2025-06 的日線資料（興櫃標的無 TWSE 月抓路徑）",
        note="興櫃無 TWSE 月抓路徑；yfinance 失敗亦不執行 fallback，不偽造資料",
    )
    _patch_router(monkeypatch, error=error)
    adapter = PriceHistoryAdapter(client="fake-client")

    with pytest.raises(RangeUnavailableError) as excinfo:
        await adapter.get_price_history("9999", date(2025, 6, 1), date(2025, 6, 30))

    assert excinfo.value.note == error.note
    assert str(excinfo.value) == str(error)


async def test_service_end_to_end_via_router(monkeypatch):
    # 接線後 TechnicalService seam 不变：30 個交易日嚴格遞增 close → Wilder RSI 100.0
    # （與既有 contract e2e 同推導；router seam  patched，無網路）。
    days = pd.date_range(end=pd.Timestamp(date.today()), periods=30, freq="B")
    closes = [float(i + 1) for i in range(30)]
    bars = [
        Bar(day=ts.date(), open=c - 0.5, high=c + 0.5, low=c - 1.0, close=c, volume=1500.0)
        for ts, c in zip(days, closes, strict=True)
    ]
    _patch_router(
        monkeypatch,
        result=AdjustedRange(
            source="twse",
            market=LISTED,
            name="測試股",
            bars=bars,
            adjusted=bars,
            events=[],
            notes=[],
        ),
    )
    adapter = PriceHistoryAdapter(client=object())

    result = await TechnicalService(adapter).get_rsi("2330")

    assert result.current == pytest.approx(100.0)
    assert result.signal == "overbought"  # 100.0 > settings.rsi_overbought (70)
    assert result.period == 14
