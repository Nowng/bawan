"""STOCK_DAY: one listed security's daily trading for one calendar month.

``GET https://www.twse.com.tw/exchangeReport/STOCK_DAY?response=json&stockNo=2330&date=20260901``
(any day of the month). Reply::

    {"stat": "OK", "title": "115年09月 2330 台積電           各日成交資訊",
     "fields": ["日期", "成交股數", "成交金額", "開盤價", "最高價", "最低價", "收盤價", "漲跌價差", "成交筆數", "註記"],
     "data": [["115/09/01", "31,855,287", "77,463,413,685", "2,395.00", "2,440.00", "2,390.00",
               "2,440.00", "+35.00", "65,271", ""], ...]}

A code TWSE does not list, or a month without trades, answers with another ``stat`` (e.g.
"很抱歉，沒有符合條件的資料!") and no data. Prices are "--" on days without a trade.
"""

import json
import logging
import time
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

import requests

from ...platform.api_client import TWSEAPIClient
from ...platform.date_helper import parse_roc_date
from ...platform.errors import DeadlineExceeded, UpstreamFormatError, UpstreamUnavailable
from ...platform.parse import decimal_or_none, int_or_none
from ..caching import month_cache_ttl
from ..columns import column_index

logger = logging.getLogger(__name__)

STOCK_DAY_URL = "https://www.twse.com.tw/exchangeReport/STOCK_DAY"
FIELDS = ("日期", "成交股數", "成交金額", "開盤價", "最高價", "最低價", "收盤價", "漲跌價差", "成交筆數")

_MONTH_FETCH_ATTEMPTS = 3
_RETRY_BACKOFF_SECONDS = (1.0, 2.0)
# Live-probed 2026-12-31: TWSE answers legitimately-empty months with these stat strings.
# The date embedded in "查詢日期小於…" moves with the data boundary, so match substrings.
_NO_DATA_MARKERS = ("沒有符合條件的資料", "查詢日期大於今日", "查詢日期小於")


@dataclass(frozen=True)
class StockDayRow:
    day: date
    volume: int | None        # 成交股數 (shares)
    value: int | None         # 成交金額 (NT$)
    open: Decimal | None      # Decimal keeps the printed digits ("2440.00"); None on "--"
    high: Decimal | None
    low: Decimal | None
    close: Decimal | None
    change: str                  # 漲跌價差 exactly as published: " 0.00", "+35.00", "-15.00"
    transactions: int | None  # 成交筆數


@dataclass(frozen=True)
class StockDayMonth:
    code: str
    name: str                    # from the title; "" if the title has an unexpected shape
    title: str
    rows: list[StockDayRow]


def stock_day_month(client: TWSEAPIClient, code: str, year: int, month: int) -> StockDayMonth | None:
    """``code``'s trading days in ``year``-``month``, or None when TWSE has none (not a listed
    code, or no trades that month). Raises ``UpstreamFormatError`` if the columns changed or
    ``stat`` carries an unexpected value. Transient failures (network errors, HTML bodies,
    unknown stats) retry up to ``_MONTH_FETCH_ATTEMPTS`` times with backoff; retries bypass
    the response cache so a poisoned month cannot be replayed."""
    for attempt in range(_MONTH_FETCH_ATTEMPTS):
        try:
            resp = client.fetch_json(
                STOCK_DAY_URL,
                params={"response": "json", "stockNo": code, "date": f"{year}{month:02d}01"},
                cache_ttl=month_cache_ttl(year, month) if attempt == 0 else 0,
            )
            return _parse_stock_day(resp, code, year, month)
        except (UpstreamUnavailable, DeadlineExceeded):
            raise  # breaker open / budget spent: honoring the guard is the point — never retry
        except (UpstreamFormatError, json.JSONDecodeError, requests.RequestException) as exc:
            if attempt >= _MONTH_FETCH_ATTEMPTS - 1:
                raise
            logger.warning(
                "STOCK_DAY %s %04d-%02d attempt %d/%d failed (%s: %s); retrying in %.1fs",
                code, year, month, attempt + 1, _MONTH_FETCH_ATTEMPTS,
                type(exc).__name__, exc, _RETRY_BACKOFF_SECONDS[attempt],
            )
            time.sleep(_RETRY_BACKOFF_SECONDS[attempt])
    # Unreachable: the final attempt either returned or re-raised.
    raise UpstreamFormatError(f"STOCK_DAY {code} {year}-{month:02d}：重試耗盡")


def _parse_stock_day(resp, code: str, year: int, month: int) -> StockDayMonth | None:
    if not isinstance(resp, dict):
        raise UpstreamFormatError(f"STOCK_DAY 回應不是 JSON 物件：{str(resp)[:120]}")
    stat = resp.get("stat")
    data = resp.get("data")
    if stat == "OK":
        if not data:
            return None  # an OK month with no rows is legitimately empty
    elif isinstance(stat, str) and not data and any(m in stat for m in _NO_DATA_MARKERS):
        return None  # probe-confirmed no-data answers (unlisted code / future / pre-boundary month)
    else:
        raise UpstreamFormatError(f"STOCK_DAY {code} {year}-{month:02d} 異常 stat：{str(stat)[:80]!r}")
    col = column_index(resp.get("fields"), FIELDS, "STOCK_DAY")
    rows = []
    for r in data:
        day = parse_roc_date(r[col["日期"]])
        if day is None:
            raise UpstreamFormatError(f"STOCK_DAY 日期格式已變更：{r[col['日期']]!r}")
        rows.append(StockDayRow(
            day=day,
            volume=int_or_none(r[col["成交股數"]]),
            value=int_or_none(r[col["成交金額"]]),
            open=decimal_or_none(r[col["開盤價"]]),
            high=decimal_or_none(r[col["最高價"]]),
            low=decimal_or_none(r[col["最低價"]]),
            close=decimal_or_none(r[col["收盤價"]]),
            change=str(r[col["漲跌價差"]]),
            transactions=int_or_none(r[col["成交筆數"]]),
        ))
    title = str(resp.get("title", ""))
    # title: "115年09月 2330 台積電           各日成交資訊"
    parts = title.split()
    name = parts[2] if len(parts) >= 3 and parts[1] == code else ""
    return StockDayMonth(code=code, name=name, title=title, rows=rows)
