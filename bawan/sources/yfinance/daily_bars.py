"""yfinance 日線 range 抓取模組（longrange T7）。

Specs: bawan.sources.yfinance.range-fetch、bawan.sources.yfinance.dependency-policy
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.2/§6.5/§6.6

fetch_range(symbol, start, end) 以 yfinance raw 模式（auto_adjust=False）一次抓整段
日線，回傳 bawan 原生型別（RangeBars：日線 bars＋逐根調整因子＋合成事件）。

命名註記：本套件名與第三方套件 yfinance 相同（設計文件 §6.2 已接受並標註）——
函式內的 ``import yfinance`` 為絕對 import（Python 3 預設），不受本套件名影響；
yfinance 僅允許在函式內 import（模組體不得依賴，spec range-fetch 契約）。

型別自主（不反向 import bawan.market_data——price_series.py 已 import
bawan.sources.*，反向會形成循環）：RangeBar/RangeEvent/RangeBars 在本檔定義；
router 層（T8）負責轉接 bawan.market_data 的既有型別。
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date, timedelta
from typing import Any

__all__ = [
    "EmptyRangeError",
    "RangeBar",
    "RangeBars",
    "RangeEvent",
    "RangeFetchError",
    "YfinanceRangeError",
    "fetch_range",
]


class YfinanceRangeError(Exception):
    """yfinance range 抓取失敗的基類。"""


class EmptyRangeError(YfinanceRangeError):
    """yfinance history() 回傳空資料（spec：不得 silently 回空，擲具名例外）。"""


class RangeFetchError(YfinanceRangeError):
    """yfinance 呼叫失敗（套件缺失、網路、API 例外等）。"""


@dataclass(frozen=True)
class RangeBar:
    """單日日線（raw OHLCV，未還權）。OHLC 可能為 None（上游缺資料）。"""

    day: date
    open: float | None
    high: float | None
    low: float | None
    close: float | None
    volume: float


@dataclass(frozen=True)
class RangeEvent:
    """合成的除權息事件（近似值，非 TWSE 公布參考價——design §6.5）。

    kind：除息（僅股息）／除權（僅分割）／權息（兩者皆有的日子）。
    close_before＝前一日 raw close；factor＝R_{e-1}/R_e（R_d＝AdjClose_d/Close_d）；
    reference＝close_before × factor（理論除權息參考價）。
    """

    day: date
    kind: str
    close_before: float
    factor: float
    reference: float


@dataclass(frozen=True)
class RangeBars:
    """fetch_range 回傳值：raw bar 序列＋逐根調整因子序列＋合成事件序列。

    adjustments[i] 對應 bars[i] 的 AdjClose/Close 比率；無法計算（缺資料）時為
    None，由 router 層（T8）決定調整價序列的處理。as_of＝資料抓取日（date）。
    """

    symbol: str
    start: date
    end: date
    bars: list[RangeBar]
    adjustments: list[float | None]
    events: list[RangeEvent]
    as_of: date


def _as_float(value: Any) -> float | None:
    """NaN/None/非數值 → None；其餘 → float。"""
    if value is None:
        return None
    try:
        result = float(value)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(result) else result


def fetch_range(
    symbol: str, start: date, end: date, *, events_until: date | None = None
) -> RangeBars:
    """抓 [start, end] 整段日線（移除 TWSE 月 chunk 的 12 個月上限——design §6.6）。

    yfinance history() 的 end 為 exclusive → 內部傳 end+1 日；auto_adjust=False
    取 raw OHLCV＋Adj Close＋Dividends＋Stock Splits，事件由 Adj Close 比率跳躍
    合成（design §6.5）。空結果或上游例外擲 EmptyRangeError/RangeFetchError，
    不得 silently 回空（spec range-fetch 契約）。

    events_until（T10）：晚於 end 時把抓取窗口延長至該日——事件合成需要今日
    以前的 bar（與 TWSE 路徑 fetch_exright_events(..., taipei_today()) 語意對齊）；
    Yahoo AdjClose 以最新資料日為基準（實測 2330.TW max |ΔR| = 2.4e-7），bars × R
    天然還原至今天。回傳 bars/adjustments slice 回請求的 [start, end]，events
    保留延長窗口，契約 end 仍為請求末日。slice 後為空擲 EmptyRangeError（禁 silent empty）。
    """
    if start > end:
        raise ValueError(f"start ({start}) 不可晚於 end ({end})")
    try:
        import yfinance as yf
    except ImportError as exc:
        raise RangeFetchError(f"yfinance 不可用（{exc}）；請先安裝主依賴") from exc
    fetch_end = events_until if events_until is not None and events_until > end else end
    try:
        frame = yf.Ticker(symbol).history(
            start=start,
            end=fetch_end + timedelta(days=1),
            interval="1d",
            auto_adjust=False,
        )
    except Exception as exc:
        raise RangeFetchError(f"yfinance history({symbol}) 失敗：{exc}") from exc
    if frame is None or len(frame) == 0:
        raise EmptyRangeError(
            f"yfinance history({symbol}, {start}..{fetch_end}) 回傳無資料"
        )

    days = [ts.date() for ts in frame.index]
    opens = [_as_float(v) for v in frame["Open"]]
    highs = [_as_float(v) for v in frame["High"]]
    lows = [_as_float(v) for v in frame["Low"]]
    closes = [_as_float(v) for v in frame["Close"]]
    volumes = [_as_float(v) for v in frame["Volume"]]
    bars = [
        RangeBar(
            day=day,
            open=open_,
            high=high,
            low=low,
            close=close,
            volume=(volume if volume is not None else 0.0),
        )
        for day, open_, high, low, close, volume in zip(days, opens, highs, lows, closes, volumes, strict=True)
    ]

    # 逐根調整因子 R = AdjClose/Close（design §6.5：adjusted = raw × R）。
    if "Adj Close" in frame:
        adj_closes = [_as_float(v) for v in frame["Adj Close"]]
    else:
        adj_closes = [None] * len(frame)
    adjustments: list[float | None] = []
    for close, adj_close in zip(closes, adj_closes, strict=True):
        if close is None or adj_close is None or close == 0.0:
            adjustments.append(None)
        else:
            adjustments.append(adj_close / close)

    # 事件合成：Dividends/Stock Splits 非零日，factor 由 Adj 比率跳躍推導。
    if "Dividends" in frame:
        dividends = [_as_float(v) or 0.0 for v in frame["Dividends"]]
    else:
        dividends = [0.0] * len(frame)
    if "Stock Splits" in frame:
        splits = [_as_float(v) or 0.0 for v in frame["Stock Splits"]]
    else:
        splits = [0.0] * len(frame)

    events: list[RangeEvent] = []
    for i in range(1, len(bars)):
        dividend, split = dividends[i], splits[i]
        if dividend == 0.0 and split == 0.0:
            continue
        prev_close = bars[i - 1].close
        prev_ratio, ratio = adjustments[i - 1], adjustments[i]
        if prev_close is None or prev_ratio is None or ratio is None or ratio == 0.0:
            continue  # 資料不足以合成 factor（首根/缺值）——跳過、不捏造
        if dividend != 0.0 and split != 0.0:
            kind = "權息"
        elif dividend != 0.0:
            kind = "除息"
        else:
            kind = "除權"
        factor = prev_ratio / ratio
        events.append(
            RangeEvent(
                day=bars[i].day,
                kind=kind,
                close_before=prev_close,
                factor=factor,
                reference=prev_close * factor,
            )
        )

    # slice 回請求區間（T10）：bars/adjustments 截到 end；events 保留延長窗口（至今天）。
    keep = [i for i, bar in enumerate(bars) if bar.day <= end]
    if not keep:
        raise EmptyRangeError(
            f"yfinance history({symbol}, {start}..{fetch_end}) 於請求區間 {start}..{end} 內無 bar"
        )
    bars = [bars[i] for i in keep]
    adjustments = [adjustments[i] for i in keep]

    return RangeBars(
        symbol=symbol,
        start=start,
        end=end,
        bars=bars,
        adjustments=adjustments,
        events=events,
        as_of=date.today(),
    )
