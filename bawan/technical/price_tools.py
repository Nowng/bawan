# P2d port: adapted from TWSEMCPServer/tools/analytics/price_tools.py (spec node bawan.technical.price-tools).
# 長 range fetch 改造（委派 price_range router、移除月份上限等）見
# docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md。
"""還原權息股價 and 技術指標 for one listed or OTC stock.

Daily prices and ex-rights data are fetched through services/price_range.py, which routes spans of
at most 30 days to the TWSE/TPEX monthly path (exchange-announced ex-rights references) and longer
spans to yfinance with event-synthesized approximate adjustment factors; every reply states its
source.

Both reply with text and with the same data as structured content (``AdjustedPriceHistory``,
``TechnicalIndicators``; see toolkit/structured.py). Their size is bounded by the requested span and
the 60-day list."""

import calendar
from dataclasses import dataclass
from datetime import date
from typing import TYPE_CHECKING, Annotated, cast

from fastmcp.exceptions import ToolError
from fastmcp.tools import ToolResult
from pydantic import Field

from ..market_data.services.price_range import RangeUnavailableError, fetch_adjusted_range
from ..platform.api_client import TWSEAPIClient
from ..platform.date_helper import taipei_today
from ..platform.decorators import handle_api_errors
from ..platform.structured import output_schema, structured_reply
from .indicators import bollinger, kd, macd, rsi, sma

if TYPE_CHECKING:
    from ..platform.registry import ToolRegistrar

# 60-day MA and MACD(26+9) need ~90 trading days of history before the first shown value.
INDICATOR_MONTHS = 7
MA_PERIODS = (5, 10, 20, 60)

Code = Annotated[str, Field(description="股票代號")]
Name = Annotated[str, Field(description="公司簡稱")]
MarketName = Annotated[str, Field(description="上市、上櫃或興櫃")]
Day = Annotated[date, Field(description="交易日（西元）")]


@dataclass(frozen=True)
class AdjustedBar:
    """一個交易日；價格已依該日之後到今天的每次除權息往前還原。"""

    day: Day
    open: Annotated[float | None, Field(description="還原開盤價（元）")]
    high: Annotated[float | None, Field(description="還原最高價（元）")]
    low: Annotated[float | None, Field(description="還原最低價（元）")]
    close: Annotated[float | None, Field(description="還原收盤價（元）")]
    raw_close: Annotated[float | None, Field(description="原始（未還原）收盤價（元）")]
    volume: Annotated[float, Field(description="成交量（股）")]


@dataclass(frozen=True)
class Adjustment:
    """一次除權息事件，以及套用到之前每個價格的還原因子。"""

    day: Annotated[date, Field(description="除權息交易日（西元）")]
    kind: Annotated[str, Field(description="除權、除息 或 權息")]
    close_before: Annotated[float, Field(description="除權息前收盤價（元）")]
    reference: Annotated[float, Field(description="除權息參考價（元）")]
    factor: Annotated[float, Field(description="還原因子＝參考價÷除權息前收盤價；之前的每個價格乘上它")]


@dataclass(frozen=True)
class AdjustedPriceHistory:
    """一檔股票的還原權息日K。"""

    code: Code
    name: Name
    market: MarketName
    adjustments: Annotated[list[Adjustment], Field(description="查詢期間第一天至今的除權息事件，由舊到新；空＝還原價等於原始價")]
    bars: Annotated[list[AdjustedBar], Field(description="每個交易日，由舊到新")]


@dataclass(frozen=True)
class IndicatorDay:
    """一個交易日的技術指標（歷史資料不足以計算的為 null）。"""

    day: Day
    close: Annotated[float, Field(description="收盤價（元；adjusted 為 true 時是還原權息價）")]
    ma5: Annotated[float | None, Field(description="5 日均線")]
    ma10: Annotated[float | None, Field(description="10 日均線")]
    ma20: Annotated[float | None, Field(description="20 日均線")]
    ma60: Annotated[float | None, Field(description="60 日均線")]
    k: Annotated[float | None, Field(description="KD(9,3,3) 的 K")]
    d: Annotated[float | None, Field(description="KD(9,3,3) 的 D")]
    rsi14: Annotated[float | None, Field(description="RSI(14)")]
    dif: Annotated[float | None, Field(description="MACD(12,26,9) 的 DIF")]
    macd: Annotated[float | None, Field(description="MACD(12,26,9) 的訊號線（DIF 的 9 日 EMA）")]
    osc: Annotated[float | None, Field(description="MACD 柱狀體＝DIF－MACD")]
    bollinger_upper: Annotated[float | None, Field(description="布林通道(20,2) 上軌")]
    bollinger_middle: Annotated[float | None, Field(description="布林通道(20,2) 中軌（20 日均線）")]
    bollinger_lower: Annotated[float | None, Field(description="布林通道(20,2) 下軌")]
    volume: Annotated[float, Field(description="成交量（股）")]
    volume_ma5: Annotated[float | None, Field(description="5 日均量（股）")]
    volume_ma20: Annotated[float | None, Field(description="20 日均量（股）")]


@dataclass(frozen=True)
class TechnicalIndicators:
    """一檔股票最近交易日的技術指標。"""

    code: Code
    name: Name
    market: MarketName
    adjusted: Annotated[bool, Field(description="是否以還原權息價計算")]
    sample_start: Annotated[date, Field(description="計算所用樣本的第一個交易日（西元）")]
    sample_days: Annotated[int, Field(description="計算所用樣本的交易日數")]
    days: Annotated[list[IndicatorDay], Field(description="最近的交易日，由舊到新；最後一筆是最新一日")]


def _fmt(v: float | None, digits: int = 2) -> str:
    return "-" if v is None else f"{v:,.{digits}f}"


def _shift_month(y: int, m: int, delta: int) -> tuple[int, int]:
    """(y, m) shifted by delta months (delta may be negative); derives a range start from its end."""
    total = y * 12 + (m - 1) + delta
    return total // 12, total % 12 + 1


def parse_months(start_month: str, end_month: str) -> tuple[tuple[int, int] | str | None, int]:
    """(end (y, m), month count) for YYYYMM inputs, defaulting to the last 3 months (end None);
    (the Chinese error, 0) for a bad span. No upper bound: services/price_range.py routes long
    spans to yfinance."""
    if not start_month:
        return None, 3
    try:
        sy, sm = int(start_month[:4]), int(start_month[4:6])
        end = end_month or start_month
        ey, em = int(end[:4]), int(end[4:6])
        date(sy, sm, 1)  # raises ValueError for a month that does not exist
        date(ey, em, 1)
        if len(start_month) != 6 or len(end) != 6:
            raise ValueError
    except ValueError:
        return "月份格式錯誤，請使用 YYYYMM，例如 \"202601\"", 0
    count = (ey - sy) * 12 + (em - sm) + 1
    if count < 1:
        return "起始月份不可晚於結束月份", 0
    return (ey, em), count


def register_tools(mcp: "ToolRegistrar", client: TWSEAPIClient | None = None) -> None:
    _client = client or TWSEAPIClient.get_instance()

    @mcp.tool(output_schema=output_schema(AdjustedPriceHistory))
    @handle_api_errors(use_code_param=True)
    def get_adjusted_price_history(code: str, start_month: str = "", end_month: str = "") -> ToolResult:
        """查詢上市或上櫃股票的「還原權息」日K（還原股價）：把除權息造成的價格缺口還原，才能正確比較長期漲跌與報酬。
        還原因子：30 日以下的區間用證交所／櫃買中心公告的除權息參考價（參考價÷除權息前收盤價）往前回溯調整；
        更長的區間改走 yfinance，以事件合成之近似因子調整——輸出會標明資料來源與近似說明。

        回傳：每個交易日的還原開高低收、原始收盤價、成交量（股），以及期間內套用的除權息事件與還原因子

        Args:
            code: 股票代號，例如 "2330"、"6488"（自動判斷上市或上櫃）
            start_month: 起始月份 西元 YYYYMM（選填，預設最近 3 個月）
            end_month: 結束月份 西元 YYYYMM（選填，預設同 start_month）
        """
        end, count = parse_months(start_month.strip(), end_month.strip())
        if isinstance(end, str):
            raise ToolError(end)
        today = taipei_today().date()
        if end is None:  # 預設最近 3 個日曆月，結束日＝今天
            start_d, end_d = date(*_shift_month(today.year, today.month, -2), 1), today
        else:  # 結束日＝結束月最後一日，但不抓未來日（還原至今天語意）
            start_d = date(*_shift_month(*end, -(count - 1)), 1)
            end_d = min(date(*end, calendar.monthrange(*end)[1]), today)
        try:
            fetched = fetch_adjusted_range(_client, code.strip(), start_d, end_d)
        except RangeUnavailableError as e:
            raise ToolError(f"{e}\n說明：{e.note}" if e.note else str(e)) from e
        market, name = fetched.market, fetched.name
        if not fetched.bars or market == "unknown":
            raise ToolError(f"查無 {code} 在 {start_d}～{end_d} 的上市／上櫃交易資料")

        # 還原要考慮查詢區間之後到今天的除權息，否則較早的價格會少乘後面的因子
        # （events 與還原序列由 price_range router 計算：TWSE 用公告參考價、yfinance 用事件合成近似因子）
        result = AdjustedPriceHistory(
            code.strip(), name, market,
            [Adjustment(e.day, e.kind, e.close_before, e.reference, e.factor) for e in fetched.events],
            [AdjustedBar(adj.day, adj.open, adj.high, adj.low, adj.close, raw.close, raw.volume)
             for raw, adj in zip(fetched.bars, fetched.adjusted, strict=True)],
        )
        lines = [f"【{name}({code}) {market} 還原權息日K {result.bars[0].day}～{result.bars[-1].day}】"
                 f"（共 {len(result.bars)} 個交易日）",
                 f"資料來源: {'TWSE' if fetched.source == 'twse' else 'yfinance'}"]
        lines.extend(fetched.notes)
        if result.adjustments:
            lines.append("還原事件: " + "；".join(
                f"{e.day} {e.kind} 前收 {e.close_before:g} → 參考價 {e.reference:g}（因子 {e.factor:.6f}）"
                for e in result.adjustments
            ))
        else:
            lines.append("期間至今無除權息事件，還原價等於原始價")
        lines.append("")
        for bar in result.bars:
            lines.append(
                f"{bar.day} | 開:{_fmt(bar.open)} 高:{_fmt(bar.high)} 低:{_fmt(bar.low)} 收:{_fmt(bar.close)} | "
                f"原始收盤:{_fmt(bar.raw_close)} | 量:{bar.volume:,.0f}"
            )
        return structured_reply("\n".join(lines), result)

    @mcp.tool(output_schema=output_schema(TechnicalIndicators))
    @handle_api_errors(use_code_param=True)
    def get_technical_indicators(code: str, adjusted: bool = True, days: int = 10) -> ToolResult:
        """計算上市或上櫃股票的技術指標（以最近約半年的日K計算，預設使用還原權息價避免除權息缺口干擾）：
        均線 MA5/10/20/60、KD(9,3,3)、RSI(14)、MACD(12,26,9)、布林通道(20,2)、成交量均量。
        取數經 price_range router（7 個月跨度＞30 日→ yfinance），輸出會標明資料來源與近似說明。

        回傳：最新一日各指標數值與相對位置描述（收盤相對均線、K 與 D、DIF 與 MACD 的高低），
        以及最近 days 個交易日的收盤、MA5/MA20、K/D、RSI、DIF/MACD/OSC

        Args:
            code: 股票代號，例如 "2330"、"6488"（自動判斷上市或上櫃）
            adjusted: 是否使用還原權息價（預設 True）
            days: 列出最近幾個交易日的指標（預設 10，最多 60）
        """
        days = max(1, min(days, 60))
        today = taipei_today().date()
        start_d = date(*_shift_month(today.year, today.month, -(INDICATOR_MONTHS - 1)), 1)
        try:
            fetched = fetch_adjusted_range(_client, code.strip(), start_d, today)
        except RangeUnavailableError as e:
            raise ToolError(f"{e}\n說明：{e.note}" if e.note else str(e)) from e
        market, name = fetched.market, fetched.name
        pairs = [(raw, adj) for raw, adj in zip(fetched.bars, fetched.adjusted, strict=True)
                 if None not in (raw.high, raw.low, raw.close)]
        if len(pairs) < 30 or market == "unknown":
            raise ToolError(f"查無 {code} 足夠的上市／上櫃交易資料計算技術指標（僅 {len(pairs)} 個交易日）")
        bars = [adj if adjusted else raw for raw, adj in pairs]

        # Days without a high, low or close were dropped above.
        closes = cast(list[float], [b.close for b in bars])
        highs = cast(list[float], [b.high for b in bars])
        lows = cast(list[float], [b.low for b in bars])
        volumes = [b.volume for b in bars]
        mas = {n: sma(closes, n) for n in MA_PERIODS}
        vol_ma5, vol_ma20 = sma(volumes, 5), sma(volumes, 20)
        k, d = kd(highs, lows, closes)
        rsi14 = rsi(closes, 14)
        dif, sig, osc = macd(closes)
        upper, mid, lower = bollinger(closes)

        result = TechnicalIndicators(code.strip(), name, market, adjusted, bars[0].day, len(bars), [
            IndicatorDay(bars[j].day, closes[j], mas[5][j], mas[10][j], mas[20][j], mas[60][j], k[j], d[j], rsi14[j],
                         dif[j], sig[j], osc[j], upper[j], mid[j], lower[j], volumes[j], vol_ma5[j], vol_ma20[j])
            for j in range(max(0, len(bars) - days), len(bars))
        ])

        last = result.days[-1]
        c = last.close
        ma = {n: getattr(last, f"ma{n}") for n in MA_PERIODS}
        rel = lambda a, b: "高於" if a > b else ("低於" if a < b else "等於")  # noqa: E731
        lines = [
            f"【{name}({code}) {market} 技術指標 {last.day}】（{'還原權息價' if adjusted else '原始價'}，"
            f"樣本 {len(bars)} 個交易日：{bars[0].day}～{last.day}）",
            f"資料來源: {'TWSE' if fetched.source == 'twse' else 'yfinance'}",
        ]
        lines.extend(fetched.notes)
        lines += [
            f"收盤: {_fmt(c)} | " + " | ".join(
                f"MA{n}: {_fmt(ma[n])}（收盤{rel(c, ma[n])}）" if ma[n] is not None else f"MA{n}: -"
                for n in MA_PERIODS
            ),
            f"KD(9): K={_fmt(last.k)} D={_fmt(last.d)}（K{rel(last.k, last.d)}D）| RSI(14): {_fmt(last.rsi14)}",
            f"MACD: DIF={_fmt(last.dif)} MACD={_fmt(last.macd)} OSC={_fmt(last.osc)}"
            + (f"（DIF{rel(last.dif, last.macd)}MACD）" if last.dif is not None and last.macd is not None else ""),
            f"布林(20,2): 上軌 {_fmt(last.bollinger_upper)} / 中軌 {_fmt(last.bollinger_middle)} / "
            f"下軌 {_fmt(last.bollinger_lower)}"
            + (f"（收盤{'在上軌之上' if c > last.bollinger_upper else '在下軌之下' if c < last.bollinger_lower else '在通道內'}）"
               if last.bollinger_upper and last.bollinger_lower is not None else ""),
            f"成交量: {last.volume:,.0f} 股 | 5日均量 {_fmt(last.volume_ma5, 0)} | 20日均量 {_fmt(last.volume_ma20, 0)}",
            "",
            f"最近 {days} 個交易日：",
        ]
        for row in result.days:
            lines.append(
                f"{row.day} | 收:{_fmt(row.close)} MA5:{_fmt(row.ma5)} MA20:{_fmt(row.ma20)} | "
                f"K:{_fmt(row.k)} D:{_fmt(row.d)} | RSI:{_fmt(row.rsi14)} | "
                f"DIF:{_fmt(row.dif)} MACD:{_fmt(row.macd)} OSC:{_fmt(row.osc)}"
            )
        return structured_reply("\n".join(lines), result)
