"""跨度路由器：依請求天數決定資料來源（T8）。

跨度 ≤ RANGE_SWITCH_DAYS 走 TWSE 月抓既有路徑（fetch_daily_bars ＋ 除權息 ＋ adjust_bars，
還原語意與 price_tools 一致）；跨度 > 30 日改走 yfinance 整段抓取（fetch_range）。
來源以「整段」為單位切換、不混接（no-source-mixing）；yfinance 失敗直接上拋，
降級/重試策略由後續任務（T9）處理。

Specs:
- bawan.market-data.price-range.span-routing（RANGE_SWITCH_DAYS=30；跨度＝日曆日 end-start+1）
- bawan.market-data.price-range.adjusted-range-contract（AdjustedRange 欄位契約；market 以字面量表達）
- bawan.market-data.price-range.no-source-mixing（不混接、不靜默降級、不 patch 上游）
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.3
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from datetime import date
from typing import Literal

from bawan.market_data.services.price_series import (
    Bar,
    ExRightEvent,
    adjust_bars,
    fetch_daily_bars,
    fetch_exright_events,
)
from bawan.platform.api_client import TWSEAPIClient
from bawan.platform.date_helper import taipei_today
from bawan.sources.ticker_map.store import TickerMapStore
from bawan.sources.yfinance.daily_bars import fetch_range

RANGE_SWITCH_DAYS = 30

Market = Literal["上市", "上櫃", "興櫃", "unknown"]


@dataclass(frozen=True)
class AdjustedRange:
    """fetch_adjusted_range 的統一回傳：raw 與還原序列、除權息事件、來源標註。

    market 不得為 None——查無時以 ``"unknown"`` 字面量表達（adjusted-range-contract）。
    """

    source: Literal["twse", "yfinance"]
    market: Market
    name: str
    bars: list[Bar]
    adjusted: list[Bar]
    events: list[ExRightEvent]
    notes: list[str] = field(default_factory=list)


def fetch_adjusted_range(
    client: TWSEAPIClient,
    code: str,
    start: date,
    end: date,
    *,
    store: TickerMapStore | None = None,
) -> AdjustedRange:
    """抓取 ``start``～``end``（含首尾）整段日線，依跨度自動選擇來源。

    跨度（日曆日，end-start+1）≤ ``RANGE_SWITCH_DAYS`` 走 TWSE 月抓；
    否則走 yfinance 整段抓取。回傳的 ``adjusted`` 為向後還原權息序列，
    ``events`` 為除權息事件，``notes`` 標註來源差異供上層轉註。
    """
    span_days = (end - start).days + 1
    if span_days <= RANGE_SWITCH_DAYS:
        return _fetch_twse(client, code, start, end)
    return _fetch_yfinance(client, code, start, end, store=store)


def _months_between(start: date, end: date) -> list[tuple[int, int]]:
    """start～end 覆蓋的日曆月（ oldest first）。"""
    months: list[tuple[int, int]] = []
    y, m = start.year, start.month
    while (y, m) <= (end.year, end.month):
        months.append((y, m))
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return months


def _fetch_twse(client: TWSEAPIClient, code: str, start: date, end: date) -> AdjustedRange:
    """TWSE 月抓路徑：與既有 price_tools 同語意（事件窗口至台北今日、還原至最新）。"""
    market, name, bars = fetch_daily_bars(client, code, _months_between(start, end))
    if market is None:
        return AdjustedRange(source="twse", market="unknown", name="", bars=[], adjusted=[], events=[])
    events = fetch_exright_events(client, market, code, bars[0].day, taipei_today().date())
    return AdjustedRange(
        source="twse",
        market=market,
        name=name,
        bars=bars,
        adjusted=adjust_bars(bars, events),
        events=events,
        notes=[],
    )


def _fetch_yfinance(
    client: TWSEAPIClient,
    code: str,
    start: date,
    end: date,
    *,
    store: TickerMapStore | None = None,
) -> AdjustedRange:
    """yfinance 整段抓取路徑：先查 ticker_map 對照表（含 freshness 守衛），未命中試慣例推導。"""
    store = store if store is not None else TickerMapStore()
    entry = store.lookup_by_twse(code)
    resolved = store.resolve_yf_symbol(code)
    symbol = resolved if isinstance(resolved, str) else resolved[0]

    span = fetch_range(symbol, start, end)

    bars = [Bar(b.day, b.open, b.high, b.low, b.close, b.volume) for b in span.bars]
    adjusted = [
        _scaled_bar(b, ratio) if ratio is not None else b
        for b, ratio in zip(bars, span.adjustments, strict=True)
    ]
    events = [
        ExRightEvent(day=e.day, close_before=e.close_before, reference=e.reference, kind=e.kind)
        for e in span.events
    ]
    return AdjustedRange(
        source="yfinance",
        market=entry.market if entry is not None else "unknown",
        name=entry.company_name if entry is not None else "",
        bars=bars,
        adjusted=adjusted,
        events=events,
        notes=[f"來源：yfinance（{symbol}，跨度 {(end - start).days + 1} 日）"],
    )


def _scaled_bar(bar: Bar, ratio: float) -> Bar:
    return replace(
        bar,
        open=_scaled(bar.open, ratio),
        high=_scaled(bar.high, ratio),
        low=_scaled(bar.low, ratio),
        close=_scaled(bar.close, ratio),
    )


def _scaled(price: float | None, ratio: float) -> float | None:
    return None if price is None else round(price * ratio, 4)
