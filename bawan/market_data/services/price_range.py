"""跨度路由器：依請求天數決定資料來源（T8＋T9）。

跨度 ≤ RANGE_SWITCH_DAYS 走 TWSE 月抓既有路徑（fetch_daily_bars ＋ 除權息 ＋ adjust_bars，
還原語意與 price_tools 一致）；跨度 > 30 日改走 yfinance 整段抓取（fetch_range）。
來源以「整段」為單位切換、不混接（no-source-mixing）。

yfinance 失敗處理（T9）：先以另一候選 suffix（.TW↔.TWO）重試一次；仍失敗才評估
TWSE fallback——興櫃無 TWSE 路徑直接回「查無」錯誤（不偽造資料）；跨度月數
×1.31s 估算超過 30 秒上限亦不執行 fallback；兩者皆擲 RangeUnavailableError（note
附說明、__cause__ 保留原例外），fallback 成功時在 notes 標註來源切換。

Specs:
- bawan.market-data.price-range.span-routing（RANGE_SWITCH_DAYS=30；跨度＝日曆日 end-start+1）
- bawan.market-data.price-range.adjusted-range-contract（AdjustedRange 欄位契約；market 以字面量表達）
- bawan.market-data.price-range.no-source-mixing（不混接、不靜默降級、不 patch 上游）
- bawan.market-data.price-range.suffix-recovery（另一 suffix 重試一次→TWSE fallback→標註；興櫃→查無錯誤）
- bawan.market-data.price-range.capped-fallback（跨度月數×1.31s＞30s→不 fallback、回錯誤＋note）
- bawan.market-data.price-range.adjusted-semantics（yfinance 路徑 events_until 延長至今日＋近似標註）
- bawan.market-data.price-range.history-depth（無 12 個月人為上限；請求起點早於最早可得資料日
  → 既有資料＋範圍註記，缺口 ≥ DEPTH_NOTE_MIN_GAP_DAYS 才標註；完全無資料 → 既有「查無」錯誤）
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.3、§6.6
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
from bawan.sources.ticker_map.store import TickerEntry, TickerMapStore
from bawan.sources.yfinance.daily_bars import RangeBars, YfinanceRangeError, fetch_range

RANGE_SWITCH_DAYS = 30
TWSE_MONTH_SECONDS = 1.31
TWSE_FALLBACK_BUDGET_SECONDS = 30.0
# history-depth：請求起點與最早可得資料日的缺口 ≥ 此天數才加範圍註記。
# 休市/連假缺口最長約 10 日曆日，取 31 與 RANGE_SWITCH_DAYS 同級避免假陽性。
DEPTH_NOTE_MIN_GAP_DAYS = 31

Market = Literal["上市", "上櫃", "興櫃", "unknown"]


class RangeUnavailableError(Exception):
    """yfinance 失敗且 TWSE fallback 不可行（興櫃無路徑／超過時間上限）時的服務層錯誤。

    ``note`` 為附帶給上層（tool 層）轉註的使用者說明；原始 yfinance 例外存於 ``__cause__``。
    """

    def __init__(self, message: str, *, note: str = "") -> None:
        super().__init__(message)
        self.note = note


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
    """yfinance 整段抓取路徑（T9）：suffix recovery → capped TWSE fallback → 錯誤附 note。

    先查 ticker_map 對照表（含 freshness 守衛），未命中試慣例推導；主要 suffix 失敗
    （空結果或上游例外，同等待遇）先以另一候選 suffix 重試一次，仍失敗才評估 fallback。
    事件窗口以 events_until 延長至今日、bars slice 回請求區間（adjusted-semantics spec）。
    """
    store = store if store is not None else TickerMapStore()
    entry = store.lookup_by_twse(code)
    resolved = store.resolve_yf_symbol(code)
    primary = resolved if isinstance(resolved, str) else resolved[0]

    errors: list[YfinanceRangeError] = []
    for symbol in _recovery_order(primary):
        try:
            span = fetch_range(symbol, start, end, events_until=taipei_today().date())
        except YfinanceRangeError as exc:
            errors.append(exc)
            continue
        return _yfinance_result(entry, span, start, end, symbol)
    return _fallback_or_error(client, code, start, end, entry, errors[-1])


# 對照表未命中時，自 yfinance 成功 suffix 推導 market（review M1）：
# probe 成功＝有資料，market 滯留 "unknown" 會被下游 consumer gate
# （market=="unknown" 丟棄檢查）無聲丟掉 recovered 資料。
_SUFFIX_MARKET = {".TWO": "上櫃", ".TW": "上市"}


def _infer_market_from_symbol(symbol: str) -> Market:
    """自成功抓取的 yf symbol suffix 推導 market；無法推導時回 "unknown" 字面量。"""
    for suffix, market in _SUFFIX_MARKET.items():
        if symbol.endswith(suffix):
            return market
    return "unknown"


def _recovery_order(primary: str) -> list[str]:
    """主要 suffix 優先；若有互換候選（.TW↔.TWO）則附隨重試一次。"""
    order = [primary]
    if primary.endswith(".TW"):
        order.append(primary[: -len(".TW")] + ".TWO")
    elif primary.endswith(".TWO"):
        order.append(primary[: -len(".TWO")] + ".TW")
    return order


def _yfinance_result(
    entry: TickerEntry | None,
    span: RangeBars,
    start: date,
    end: date,
    symbol: str,
) -> AdjustedRange:
    """yfinance 成功回包→統一契約（raw 逐列×factor 還原、事件映射、來源標註）。"""
    bars = [Bar(b.day, b.open, b.high, b.low, b.close, b.volume) for b in span.bars]
    adjusted = [
        _scaled_bar(b, ratio) if ratio is not None else b
        for b, ratio in zip(bars, span.adjustments, strict=True)
    ]
    events = [
        ExRightEvent(day=e.day, close_before=e.close_before, reference=e.reference, kind=e.kind)
        for e in span.events
    ]
    notes = [
        f"來源：yfinance（{symbol}，跨度 {(end - start).days + 1} 日）",
        "調整因子為事件合成之近似值（非 TWSE 公告參考價），"
        "與 TWSE 復權因子存在來源差異，未做等價性校正",
    ]
    # Review m3：bars 存在但調整因子全為 None→adjusted fallback 成原價，
    # 必須明確標註，否則 consumer 無從區分「未調整」與「已調整」。
    if bars and all(ratio is None for ratio in span.adjustments):
        notes.append("調整資料不可用：上游未提供調整因子，adjusted 為原始（未調整）價格")
    # history-depth：請求起點早於最早可得資料日（缺口 ≥ 門檻）→ 範圍註記；
    # 小缺口（休市/連假）不標註，避免節假日假陽性。
    if bars and (bars[0].day - start).days >= DEPTH_NOTE_MIN_GAP_DAYS:
        gap = (bars[0].day - start).days
        notes.append(
            f"請求起點 {start.isoformat()} 早於最早可得資料日 {bars[0].day.isoformat()}"
            f"（缺口 {gap} 日），僅回傳既有深度資料"
        )
    return AdjustedRange(
        source="yfinance",
        # 對照表命中→用 entry.market；未命中→自成功 suffix 推導（review M1，
        # 避免 recovered 資料被 consumer 的 unknown 丢棄 gate 無聲丟掉）。
        market=entry.market if entry is not None else _infer_market_from_symbol(symbol),
        name=entry.company_name if entry is not None else "",
        bars=bars,
        adjusted=adjusted,
        events=events,
        notes=notes,
    )


def _fallback_or_error(
    client: TWSEAPIClient,
    code: str,
    start: date,
    end: date,
    entry: TickerEntry | None,
    cause: YfinanceRangeError,
) -> AdjustedRange:
    """yfinance 候選 suffix 都失敗後的處置：興櫃→查無錯誤；超時上限→錯誤＋note；否則 TWSE fallback。"""
    months = _months_between(start, end)
    y0, m0 = months[0]
    y1, m1 = months[-1]
    if entry is not None and entry.market == "興櫃":
        raise RangeUnavailableError(
            f"查無 {code} 在 {y0}-{m0:02d}～{y1}-{m1:02d} 的日線資料（興櫃標的無 TWSE 月抓路徑）",
            note="興櫃無 TWSE 月抓路徑；yfinance 失敗亦不執行 fallback，不偽造資料",
        ) from cause
    estimate = len(months) * TWSE_MONTH_SECONDS
    if estimate > TWSE_FALLBACK_BUDGET_SECONDS:
        raise RangeUnavailableError(
            f"抓取 {code} {start.isoformat()}～{end.isoformat()} 失敗（yfinance），"
            f"TWSE fallback 預估超過 {TWSE_FALLBACK_BUDGET_SECONDS:.0f} 秒上限，不執行",
            note=(
                f"跨度 {len(months)} 個月 × {TWSE_MONTH_SECONDS}s ≈ {estimate:.1f}s ＞ "
                f"{TWSE_FALLBACK_BUDGET_SECONDS:.0f}s fallback 上限；避免 MCP tool timeout 與上游 429 限速"
            ),
        ) from cause
    result = _fetch_twse(client, code, start, end)
    result.notes.append("來源切換：yfinance 失敗，改用 TWSE 月抓")
    return result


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
