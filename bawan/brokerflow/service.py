"""brokerflow service layer (specs ``bawan.brokerflow.service.attribution-date``、
``bawan.brokerflow.service.ensure-day-data``、``bawan.brokerflow.tools.ranking-contract``、
``bawan.brokerflow.tools.summary-contract``、``bawan.brokerflow.tools.no-data-semantics``).

交易日歸屬（cutoff 預設 16:00 Asia/Taipei、可配置）＋按需抓取（歸屬日每日至多抓一次、
快取命中不重抓；BSR 無歷史查詢——explicit 非歸屬日不觸碰 client）＋分點彙總／排行／
N 日摘要。Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.2-6.3
"""

from __future__ import annotations

import dataclasses
import logging
import re
from collections.abc import Callable
from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal
from typing import Any

from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker

from bawan.brokerflow.store import (
    has_day_data,
    read_day_fetched_at,
    read_day_rows,
    read_recent_trade_dates,
    upsert_branch_flow_rows,
)
from bawan.brokerflow.types import BranchFlowRow
from bawan.market_data.trading_calendar import (
    MARKET_TIMEZONE,
    TWSETradingCalendar,
    _trading_days,
)
from bawan.platform.db import read_only_session_scope, session_scope
from bawan.platform.errors import InvalidArgument, UpstreamUnavailable
from bawan.sources.bsr.parser import parse_normal_csv

logger = logging.getLogger(__name__)

_STOCK_ID_RE = re.compile(r"\d{4}")
_SORT_FIELDS = ("buy_shares", "sell_shares", "net_shares")
_AMOUNT_QUANTUM = Decimal("0.01")

_NO_DATA_MESSAGE = (
    "查無該日分點資料：(1) 代號無效或不存在；(2) 該日無分點成交；"
    "(3) 該日資料尚未發布。BSR 僅涵蓋集中市場（上市）、限 4 碼代號，上櫃尚未支援。"
)


def _parse_trade_date(value: str) -> date:
    text = value.strip()
    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(text, fmt).date()
        except ValueError:
            continue
    raise InvalidArgument(f"trade_date 格式須為 YYYY-MM-DD 或 YYYYMMDD，收到：{value!r}")


class BrokerFlowService:
    """券商分點買賣日報表 service：歸屬日、按需抓取、排行與 N 日摘要。"""

    def __init__(
        self,
        engine: Engine,
        client: Any,
        *,
        calendar: Any = None,
        now_provider: Callable[[], datetime] | None = None,
        attribution_cutoff: time = time(16, 0),
    ) -> None:
        self._engine = engine
        self._factory = sessionmaker(bind=engine)
        self._client = client
        self._calendar = calendar if calendar is not None else TWSETradingCalendar()
        self._now_provider = (
            now_provider if now_provider is not None else lambda: datetime.now(MARKET_TIMEZONE)
        )
        self._attribution_cutoff = attribution_cutoff

    # --- attribution / ensure -------------------------------------------------

    def attribution_date(self) -> date:
        """交易日且現在時間 ≥ cutoff → 今日；否則 → 之前最近一個交易日。"""
        now = self._now_provider()
        today = now.date()
        if self._is_trading_day(today) and now.time() >= self._attribution_cutoff:
            return today
        window = _trading_days(
            today - timedelta(days=30), today - timedelta(days=1), self._calendar
        )
        if not window:
            raise RuntimeError("無法解析前一口交易日：TWSE 日曆回傳空區間")
        return window[-1]

    def _is_trading_day(self, day: date) -> bool:
        return bool(_trading_days(day, day, self._calendar))

    def ensure_day_data(
        self, stock_id: str, trade_date: date | None = None
    ) -> dict[str, Any] | None:
        """確保某交易日資料入庫；回傳 ``{"status", "trade_date", "row_count"}``。

        快取命中 → ``status="cached"``（不觸 client）；歸屬日且無快取 → 抓取＋解析＋
        upsert → ``status="fetched"``；BSR 回查無資料 → ``None``（不快取、不 ToolError）；
        explicit 非歸屬日不在 store → ``None``（BSR 無歷史查詢，不觸碰 client）。
        抓取失敗 exception 直接 propagate（由上層決定降級或raise）。
        """
        day = trade_date if trade_date is not None else self.attribution_date()
        with read_only_session_scope(self._factory) as session:
            if has_day_data(session, stock_id, day):
                return {
                    "status": "cached",
                    "trade_date": day.isoformat(),
                    "row_count": len(read_day_rows(session, stock_id, day)),
                }
        if trade_date is not None and day != self.attribution_date():
            logger.info("brokerflow: explicit day %s 非歸屬日且未覆蓋，跳過抓取", day)
            return None
        raw = self._client.fetch_normal_csv(stock_id)
        if raw is None:
            return None
        rows = [
            dataclasses.replace(row, trade_date=day.isoformat())
            for row in parse_normal_csv(raw, stock_id)
        ]
        with session_scope(self._factory, sqlite_immediate=True) as session:
            upsert_branch_flow_rows(session, rows, datetime.now(UTC))
            session.commit()
        return {
            "status": "fetched",
            "trade_date": day.isoformat(),
            "row_count": len(rows),
        }

    # --- ranking --------------------------------------------------------------

    def ranking(
        self,
        stock_id: str,
        trade_date: str | None = None,
        top_n: int = 20,
        sort_by: str = "buy_shares",
    ) -> dict[str, Any]:
        self._validate_stock_id(stock_id)
        self._validate_top_n(top_n)
        if sort_by not in _SORT_FIELDS:
            raise InvalidArgument(f"sort_by 須為 {list(_SORT_FIELDS)} 之一，收到：{sort_by!r}")
        if trade_date is None:
            ensured = self.ensure_day_data(stock_id)
            if ensured is None:
                return {
                    "status": "no_data",
                    "stock_id": stock_id,
                    "trade_date": self.attribution_date().isoformat(),
                    "message": _NO_DATA_MESSAGE,
                }
            day = date.fromisoformat(ensured["trade_date"])
            note: str | None = None
        else:
            day, note = self._resolve_explicit_day(stock_id, trade_date)
            if day == self.attribution_date() and self.ensure_day_data(stock_id, day) is None:
                return {
                    "status": "no_data",
                    "stock_id": stock_id,
                    "trade_date": day.isoformat(),
                    "message": _NO_DATA_MESSAGE,
                }
        rows, fetched_at = self._read_day(stock_id, day)
        return {
            "status": "success",
            "stock_id": stock_id,
            "trade_date": day.isoformat(),
            "sort_by": sort_by,
            "coverage": {"fetched_at": fetched_at, "note": note},
            "rows": _aggregate_ranking(rows, sort_by, top_n),
        }

    def _resolve_explicit_day(self, stock_id: str, trade_date: str) -> tuple[date, str | None]:
        """explicit trade_date：在 store → 直接用；＝歸屬日且不在 store → 抓取後服務
        （fetch-then-serve，由 ranking 層執行）；真實過去日未覆蓋 → 明確報錯，
        不靜默 fallback（design §6.3 matrix）。"""
        day = _parse_trade_date(trade_date)
        today = self._now_provider().date()
        if not self._is_trading_day(day):
            raise InvalidArgument(f"指定日 {day.isoformat()} 非交易日（TWSE 日曆），請改選交易日")
        if day > today:
            raise InvalidArgument(
                f"指定日 {day.isoformat()} 晚於今日 {today.isoformat()}，不存在未來資料"
            )
        if day == today and self._now_provider().time() < self._attribution_cutoff:
            return self.attribution_date(), "指定日尚未發布"
        with read_only_session_scope(self._factory) as session:
            if has_day_data(session, stock_id, day):
                return day, None
        if day == self.attribution_date():
            # ＝今日歸屬日且不在 store → ranking 抓取後服務（design §6.3 matrix）。
            return day, None
        # 明確過去日未覆蓋 → 報錯，不靜默 fallback 到別日（design §6.3／ranking-contract）。
        raise InvalidArgument(
            f"指定日 {day.isoformat()} 未覆蓋——BSR 無歷史查詢，"
            "資料自首次使用日起累積；或該日無分點成交"
        )

    def _read_day(self, stock_id: str, day: date) -> tuple[list[BranchFlowRow], datetime | None]:
        with read_only_session_scope(self._factory) as session:
            return (
                read_day_rows(session, stock_id, day),
                read_day_fetched_at(session, stock_id, day),
            )

    # --- summary ----------------------------------------------------------------

    def summary(self, stock_id: str, days: int = 5, top_n: int = 30) -> dict[str, Any]:
        self._validate_stock_id(stock_id)
        if isinstance(days, bool) or not isinstance(days, int) or days < 1 or days > 60:
            raise InvalidArgument(f"days 須為 1..60 的整數，收到：{days!r}")
        self._validate_top_n(top_n)
        degrade_note = ""
        covered: list[date] | None = None
        try:
            self.ensure_day_data(stock_id)
        except UpstreamUnavailable as exc:
            with read_only_session_scope(self._factory) as session:
                covered = read_recent_trade_dates(session, stock_id, days)
            if not covered:
                raise
            degrade_note = "今日資料更新失敗；"
            logger.warning("brokerflow summary: ensure 失敗但 store 有資料，降級服務：%s", exc)
        if covered is None:
            with read_only_session_scope(self._factory) as session:
                covered = read_recent_trade_dates(session, stock_id, days)
        dates = list(reversed(covered))  # store 回傳降冪；window 以升冪呈現
        if not dates:
            return {
                "status": "no_data",
                "stock_id": stock_id,
                "window": {
                    "requested_days": days,
                    "dates_present": [],
                    "first_date": None,
                    "last_date": None,
                },
                "coverage_note": (
                    "store 尚無資料：歷史自首次使用日起累積，BSR 無歷史查詢；"
                    "僅限上市 4 碼代號，上櫃尚未支援。"
                ),
                "rows": [],
            }
        rows_by_day: dict[date, list[BranchFlowRow]] = {}
        with read_only_session_scope(self._factory) as session:
            for day in dates:
                rows_by_day[day] = read_day_rows(session, stock_id, day)
        return {
            "status": "success",
            "stock_id": stock_id,
            "window": {
                "requested_days": days,
                "dates_present": [day.isoformat() for day in dates],
                "first_date": dates[0].isoformat(),
                "last_date": dates[-1].isoformat(),
            },
            "coverage_note": (
                degrade_note
                + f"覆蓋 {len(dates)} 個交易日（{dates[0].isoformat()} ～ "
                + f"{dates[-1].isoformat()}）；歷史自首次使用日起累積，BSR 無歷史查詢。"
            ),
            "rows": _aggregate_summary(rows_by_day, top_n),
        }

    # --- validation ----------------------------------------------------------------

    @staticmethod
    def _validate_stock_id(stock_id: str) -> None:
        if not _STOCK_ID_RE.fullmatch(stock_id):
            raise InvalidArgument(
                f"stock_id 須為 4 碼數字代號（上市），收到：{stock_id!r}；上櫃尚未支援"
            )

    @staticmethod
    def _validate_top_n(top_n: int) -> None:
        if isinstance(top_n, bool) or not isinstance(top_n, int) or top_n < 1 or top_n > 100:
            raise InvalidArgument(f"top_n 須為 1..100 的整數，收到：{top_n!r}")


def _aggregate_ranking(rows: list[BranchFlowRow], sort_by: str, top_n: int) -> list[dict[str, Any]]:
    """分點彙總＝所有價格級列加總；amount=Σ(price×shares) Decimal round 2。"""
    groups: dict[str, dict[str, Any]] = {}
    for row in rows:
        group = groups.setdefault(
            row.branch_code,
            {
                "branch_name": row.branch_name,
                "buy_shares": 0,
                "sell_shares": 0,
                "buy_amount": Decimal(0),
                "sell_amount": Decimal(0),
            },
        )
        group["buy_shares"] += row.buy_shares
        group["sell_shares"] += row.sell_shares
        group["buy_amount"] += row.price * row.buy_shares
        group["sell_amount"] += row.price * row.sell_shares
    items = list(groups.items())
    items.sort(
        key=lambda item: (
            item[1]["buy_shares"] - item[1]["sell_shares"]
            if sort_by == "net_shares"
            else item[1][sort_by]
        ),
        reverse=True,
    )
    result: list[dict[str, Any]] = []
    for rank, (code, group) in enumerate(items[:top_n], start=1):
        result.append(
            {
                "rank": rank,
                "branch_code": code,
                "branch_name": group["branch_name"],
                "buy_shares": group["buy_shares"],
                "sell_shares": group["sell_shares"],
                "net_shares": group["buy_shares"] - group["sell_shares"],
                "buy_amount": group["buy_amount"].quantize(_AMOUNT_QUANTUM),
                "sell_amount": group["sell_amount"].quantize(_AMOUNT_QUANTUM),
            }
        )
    return result


def _aggregate_summary(
    rows_by_day: dict[date, list[BranchFlowRow]], top_n: int
) -> list[dict[str, Any]]:
    """跨日彙總；active_days＝視窗內該分點有資料的日子數；依總活動量排序取 top_n。"""
    groups: dict[str, dict[str, Any]] = {}
    for _day, rows in rows_by_day.items():
        seen: set[str] = set()
        for row in rows:
            group = groups.setdefault(
                row.branch_code,
                {
                    "branch_name": row.branch_name,
                    "total_buy_shares": 0,
                    "total_sell_shares": 0,
                    "active_days": 0,
                    "buy_amount": Decimal(0),
                    "sell_amount": Decimal(0),
                },
            )
            group["total_buy_shares"] += row.buy_shares
            group["total_sell_shares"] += row.sell_shares
            group["buy_amount"] += row.price * row.buy_shares
            group["sell_amount"] += row.price * row.sell_shares
            if row.branch_code not in seen:
                seen.add(row.branch_code)
                group["active_days"] += 1
    items = sorted(
        groups.items(),
        key=lambda item: item[1]["total_buy_shares"] + item[1]["total_sell_shares"],
        reverse=True,
    )
    return [
        {
            "branch_code": code,
            "branch_name": group["branch_name"],
            "total_buy_shares": group["total_buy_shares"],
            "total_sell_shares": group["total_sell_shares"],
            "net_shares": group["total_buy_shares"] - group["total_sell_shares"],
            "active_days": group["active_days"],
            "buy_amount": group["buy_amount"].quantize(_AMOUNT_QUANTUM),
            "sell_amount": group["sell_amount"].quantize(_AMOUNT_QUANTUM),
        }
        for code, group in items[:top_n]
    ]
