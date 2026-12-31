"""Service-layer tests for 券商分點買賣日報表 (T5) — offline, fixture-based.

Specs: bawan.brokerflow.service.attribution-date / .ensure-day-data
       bawan.brokerflow.tools.ranking-contract / .summary-contract / .no-data-semantics
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.2-6.3

Fake calendar is a plain callable (``_trading_days`` supports it); fake client
returns the probed 2330 normal-day CSV (same fixture as test_bsr_parser.py).
"""

from __future__ import annotations

from datetime import UTC, date, datetime, time, timedelta
from decimal import Decimal

import pytest
from sqlalchemy import create_engine

from bawan.brokerflow.service import BrokerFlowService
from bawan.brokerflow.store import (
    BROKER_FLOW_METADATA,
    has_day_data,
    read_day_rows,
    upsert_branch_flow_rows,
)
from bawan.brokerflow.types import BranchFlowRow
from bawan.market_data.trading_calendar import MARKET_TIMEZONE
from bawan.platform.db import ensure_schema
from bawan.platform.errors import InvalidArgument, UpstreamUnavailable

HEADER = "序號,券商,價格,買進股數,賣出股數,,序號,券商,價格,買進股數,賣出股數"

CSV_2330 = (
    "\ufeff測試投資開發股份有限公司\r\n"
    '公司代號,="2330"\r\n'
    f"{HEADER}\r\n"
    '"1","1020\u3000\u3000京Z分公司","2130.00","130","10",,"2","1020\u3000\u3000京Z分公司","2135.00","2171","2180"\r\n'
    '"3","9B2Z台新安南","2140.00","1,234","0",,\r\n'
)

# 2026-12-28 Mon, 12-29 Tue, 12-30 Wed, 12-31 Thu, 2027-01-02 Sat.
NOW_AFTER_CUTOFF = datetime(2026, 12, 31, 17, 0, tzinfo=MARKET_TIMEZONE)
NOW_BEFORE_CUTOFF = datetime(2026, 12, 31, 10, 0, tzinfo=MARKET_TIMEZONE)


class FakeCalendar:
    """Plain-callable calendar: Mon-Fri minus explicit closures."""

    def __init__(self, closures=frozenset()) -> None:
        self._closures = set(closures)

    def __call__(self, start: date, end: date) -> list[date]:
        days = []
        current = start
        while current <= end:
            if current.weekday() < 5 and current not in self._closures:
                days.append(current)
            current += timedelta(days=1)
        return days


class BrokenCalendar:
    def __call__(self, start: date, end: date) -> list[date]:
        raise RuntimeError("TWSE 日曆無法連線")


class FakeClient:
    def __init__(self, csv: str | None = CSV_2330, error: Exception | None = None) -> None:
        self.csv = csv
        self.error = error
        self.calls: list[str] = []

    def fetch_normal_csv(self, stock_id: str) -> str | None:
        self.calls.append(stock_id)
        if self.error is not None:
            raise self.error
        return self.csv


@pytest.fixture()
def engine():
    eng = create_engine("sqlite://")
    ensure_schema(eng, BROKER_FLOW_METADATA)
    yield eng
    eng.dispose()


def _service(
    engine,
    client: FakeClient | None = None,
    *,
    now: datetime = NOW_AFTER_CUTOFF,
    calendar: FakeCalendar | BrokenCalendar | None = None,
    attribution_cutoff: time = time(16, 0),
) -> BrokerFlowService:
    return BrokerFlowService(
        engine,
        client if client is not None else FakeClient(),
        calendar=calendar if calendar is not None else FakeCalendar(),
        now_provider=lambda: now,
        attribution_cutoff=attribution_cutoff,
    )


def _seed(engine, trade_date: date, rows: list[BranchFlowRow]) -> None:
    from sqlalchemy.orm import sessionmaker

    factory = sessionmaker(bind=engine)
    with factory() as session:
        upsert_branch_flow_rows(session, rows, datetime(2026, 12, 31, 8, 0, tzinfo=UTC))
        session.commit()


def _row(day: date, code: str, name: str, price: str, buy: int, sell: int) -> BranchFlowRow:
    return BranchFlowRow(
        trade_date=day.isoformat(),
        stock_id="2330",
        branch_code=code,
        branch_name=name,
        price=Decimal(price),
        buy_shares=buy,
        sell_shares=sell,
    )


# --- attribution_date --------------------------------------------------------


def test_attribution_trading_day_after_cutoff_returns_today(engine) -> None:
    service = _service(engine, now=NOW_AFTER_CUTOFF)
    assert service.attribution_date() == date(2026, 12, 31)


def test_attribution_trading_day_before_cutoff_returns_previous_trading_day(engine) -> None:
    service = _service(engine, now=NOW_BEFORE_CUTOFF)
    assert service.attribution_date() == date(2026, 12, 30)


def test_attribution_non_trading_day_returns_previous_trading_day(engine) -> None:
    service = _service(
        engine,
        now=NOW_AFTER_CUTOFF,
        calendar=FakeCalendar(closures={date(2026, 12, 31)}),
    )
    assert service.attribution_date() == date(2026, 12, 30)


def test_attribution_custom_cutoff_moves_boundary(engine) -> None:
    service = _service(engine, now=NOW_BEFORE_CUTOFF, attribution_cutoff=time(9, 0))
    assert service.attribution_date() == date(2026, 12, 31)


def test_attribution_calendar_failure_raises_loudly(engine) -> None:
    service = _service(engine, calendar=BrokenCalendar())
    with pytest.raises(RuntimeError, match="日曆"):
        service.attribution_date()


# --- ensure_day_data ---------------------------------------------------------


def test_ensure_cached_day_skips_client(engine) -> None:
    _seed(engine, date(2026, 12, 30), [_row(date(2026, 12, 30), "1020", "京Z", "2130.00", 130, 10)])
    client = FakeClient()
    service = _service(engine, client, now=NOW_BEFORE_CUTOFF)
    result = service.ensure_day_data("2330", date(2026, 12, 30))
    assert result == {"status": "cached", "trade_date": "2026-12-30", "row_count": 1}
    assert client.calls == []


def test_ensure_fetches_parses_and_upserts(engine) -> None:
    client = FakeClient()
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    result = service.ensure_day_data("2330")
    assert result is not None
    assert result["status"] == "fetched"
    assert result["trade_date"] == "2026-12-31"
    assert result["row_count"] == 3
    assert client.calls == ["2330"]
    from sqlalchemy.orm import sessionmaker

    with sessionmaker(bind=engine)() as session:
        assert has_day_data(session, "2330", date(2026, 12, 31))
        rows = read_day_rows(session, "2330", date(2026, 12, 31))
    assert len(rows) == 3
    assert all(r.trade_date == "2026-12-31" for r in rows)


def test_ensure_no_data_returns_none_without_caching(engine) -> None:
    client = FakeClient(csv=None)
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    assert service.ensure_day_data("2330") is None
    from sqlalchemy.orm import sessionmaker

    with sessionmaker(bind=engine)() as session:
        assert not has_day_data(session, "2330", date(2026, 12, 31))


def test_ensure_second_call_is_cached(engine) -> None:
    client = FakeClient()
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    first = service.ensure_day_data("2330")
    second = service.ensure_day_data("2330")
    assert first["status"] == "fetched"
    assert second == {"status": "cached", "trade_date": "2026-12-31", "row_count": 3}
    assert client.calls == ["2330"]  # 抓取每日至多一次


def test_ensure_explicit_uncached_day_never_fetches(engine) -> None:
    # BSR 無歷史查詢：explicit past 日不在 store → None（不觸碰 client）。
    client = FakeClient()
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    assert service.ensure_day_data("2330", date(2026, 12, 29)) is None
    assert client.calls == []


def test_ensure_fetch_failure_propagates(engine) -> None:
    client = FakeClient(error=UpstreamUnavailable("BSR 抓取失敗：6 次嘗試耗盡"))
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    with pytest.raises(UpstreamUnavailable):
        service.ensure_day_data("2330")


# --- ranking ------------------------------------------------------------------


def _fetch_day(engine, now: datetime = NOW_AFTER_CUTOFF, day: date = date(2026, 12, 31)):
    _seed(
        engine,
        day,
        [
            _row(day, "1020", "京Z分公司", "2130.00", 130, 10),
            _row(day, "1020", "京Z分公司", "2135.00", 2171, 2180),
            _row(day, "9B2Z", "台新安南", "2140.00", 1234, 0),
        ],
    )


def test_ranking_aggregates_branches_across_price_levels(engine) -> None:
    _fetch_day(engine)
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330")
    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-31"
    assert result["sort_by"] == "buy_shares"
    first, second = result["rows"]
    assert first["rank"] == 1
    assert first["branch_code"] == "1020"
    assert first["branch_name"] == "京Z分公司"
    assert first["buy_shares"] == 130 + 2171
    assert first["sell_shares"] == 10 + 2180
    assert first["net_shares"] == 2301 - 2190
    assert first["buy_amount"] == Decimal("4911985.00")
    assert first["sell_amount"] == Decimal("4675600.00")
    assert second["branch_code"] == "9B2Z"
    assert second["buy_shares"] == 1234


def test_ranking_sort_by_sell_and_net(engine) -> None:
    _fetch_day(engine)
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    by_sell = service.ranking("2330", sort_by="sell_shares")
    assert [r["branch_code"] for r in by_sell["rows"]] == ["1020", "9B2Z"]
    by_net = service.ranking("2330", sort_by="net_shares")
    assert [r["branch_code"] for r in by_net["rows"]] == ["9B2Z", "1020"]


def test_ranking_top_n_truncates(engine) -> None:
    _fetch_day(engine)
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330", top_n=1)
    assert len(result["rows"]) == 1
    assert result["rows"][0]["rank"] == 1


def test_ranking_default_no_data_semantics(engine) -> None:
    service = _service(engine, FakeClient(csv=None), now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330")
    assert result["status"] == "no_data"
    assert result["stock_id"] == "2330"
    assert result["trade_date"] == "2026-12-31"
    assert "上櫃" in result["message"]


def test_ranking_explicit_past_day_not_in_store_raises(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument, match="未覆蓋"):
        service.ranking("2330", trade_date="2026-12-29")


def test_ranking_explicit_uncovered_day_raises_even_when_other_days_covered(
    engine,
) -> None:
    _fetch_day(engine, day=date(2026, 12, 30))
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument, match="未覆蓋"):
        service.ranking("2330", trade_date="2026-12-29")


def test_ranking_explicit_past_day_in_store_serves_cached(engine) -> None:
    _fetch_day(engine, day=date(2026, 12, 30))
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-30")
    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-30"


def test_ranking_explicit_attribution_day_fetches_then_serves(engine) -> None:
    client = FakeClient()
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-31")
    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-31"
    assert result["coverage"]["note"] is None
    assert result["rows"]
    assert client.calls == ["2330"]


def test_ranking_explicit_attribution_day_no_data_returns_dict(engine) -> None:
    client = FakeClient(csv=None)
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-31")
    assert result["status"] == "no_data"
    assert result["trade_date"] == "2026-12-31"
    assert "rows" not in result
    assert client.calls == ["2330"]


def test_ranking_explicit_previous_trading_day_before_cutoff_fetches(engine) -> None:
    client = FakeClient()
    service = _service(engine, client, now=NOW_BEFORE_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-30")
    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-30"
    assert result["coverage"]["note"] is None
    assert result["rows"]
    assert client.calls == ["2330"]


def test_ranking_future_day_raises(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument, match="晚於今日"):
        service.ranking("2330", trade_date="2027-01-05")


def test_ranking_non_trading_day_raises(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument, match="非交易日"):
        service.ranking("2330", trade_date="2027-01-02")  # Saturday


def test_ranking_today_before_cutoff_uses_attribution_day_with_note(engine) -> None:
    client = FakeClient()
    service = _service(engine, client, now=NOW_BEFORE_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-31")
    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-30"
    assert result["coverage"]["note"] == "指定日尚未發布"
    assert result["rows"]
    assert client.calls == ["2330"]


def test_ranking_invalid_inputs(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument):
        service.ranking("233")
    with pytest.raises(InvalidArgument):
        service.ranking("23300")
    with pytest.raises(InvalidArgument):
        service.ranking("2330", top_n=0)
    with pytest.raises(InvalidArgument):
        service.ranking("2330", top_n=101)
    with pytest.raises(InvalidArgument):
        service.ranking("2330", sort_by="bogus")
    with pytest.raises(InvalidArgument):
        service.ranking("2330", trade_date="2026/12/31")


def test_ranking_and_summary_reject_bools(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument):
        service.ranking("2330", top_n=True)
    with pytest.raises(InvalidArgument):
        service.summary("2330", days=True)
    with pytest.raises(InvalidArgument):
        service.summary("2330", top_n=True)


def test_ranking_coverage_fetched_at_present(engine) -> None:
    _fetch_day(engine, day=date(2026, 12, 30))
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    result = service.ranking("2330", trade_date="2026-12-30")
    assert result["coverage"]["fetched_at"] is not None
    assert result["coverage"]["note"] is None


# --- summary ------------------------------------------------------------------


def _seed_summary_window(engine) -> None:
    _seed(
        engine,
        date(2026, 12, 28),
        [_row(date(2026, 12, 28), "1020", "京Z分公司", "2000.00", 100, 50)],
    )
    _seed(
        engine,
        date(2026, 12, 29),
        [
            _row(date(2026, 12, 29), "1020", "京Z分公司", "2100.00", 200, 100),
            _row(date(2026, 12, 29), "9B2Z", "台新安南", "2200.00", 30, 0),
        ],
    )
    _seed(
        engine,
        date(2026, 12, 30),
        [_row(date(2026, 12, 30), "1020", "京Z分公司", "2300.00", 50, 20)],
    )


def test_summary_aggregates_window_across_days(engine) -> None:
    _seed_summary_window(engine)
    # 12-31 already cached so ensure() does not fetch (client would 404 anyway).
    _seed(
        engine,
        date(2026, 12, 31),
        [_row(date(2026, 12, 31), "1020", "京Z分公司", "2400.00", 10, 0)],
    )
    service = _service(engine, FakeClient(csv=None), now=NOW_AFTER_CUTOFF)
    result = service.summary("2330", days=5)
    assert result["status"] == "success"
    window = result["window"]
    assert window["requested_days"] == 5
    assert window["dates_present"] == [
        "2026-12-28",
        "2026-12-29",
        "2026-12-30",
        "2026-12-31",
    ]
    assert window["first_date"] == "2026-12-28"
    assert window["last_date"] == "2026-12-31"
    top = result["rows"][0]
    assert top["branch_code"] == "1020"
    assert top["total_buy_shares"] == 100 + 200 + 50 + 10
    assert top["total_sell_shares"] == 50 + 100 + 20 + 0
    assert top["active_days"] == 4
    assert top["buy_amount"] == Decimal(
        str(100 * 2000 + 200 * 2100 + 50 * 2300 + 10 * 2400)
    ).quantize(Decimal("0.01"))
    assert "無歷史查詢" in result["coverage_note"]


def test_summary_cold_start_no_data(engine) -> None:
    service = _service(engine, FakeClient(csv=None), now=NOW_AFTER_CUTOFF)
    result = service.summary("2330")
    assert result["status"] == "no_data"
    assert result["window"]["dates_present"] == []
    assert "首次使用日" in result["coverage_note"]


def test_summary_fetch_failure_with_stored_data_degrades(engine) -> None:
    _seed_summary_window(engine)
    client = FakeClient(error=UpstreamUnavailable("BSR 抓取失敗"))
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    result = service.summary("2330", days=5)
    assert result["status"] == "success"
    assert result["window"]["dates_present"] == [
        "2026-12-28",
        "2026-12-29",
        "2026-12-30",
    ]
    assert "今日資料更新失敗" in result["coverage_note"]


def test_summary_fetch_failure_without_data_raises(engine) -> None:
    client = FakeClient(error=UpstreamUnavailable("BSR 抓取失敗"))
    service = _service(engine, client, now=NOW_AFTER_CUTOFF)
    with pytest.raises(UpstreamUnavailable):
        service.summary("2330")


def test_summary_invalid_inputs(engine) -> None:
    service = _service(engine, FakeClient(), now=NOW_AFTER_CUTOFF)
    with pytest.raises(InvalidArgument):
        service.summary("abc")
    with pytest.raises(InvalidArgument):
        service.summary("2330", days=0)
    with pytest.raises(InvalidArgument):
        service.summary("2330", days=61)
    with pytest.raises(InvalidArgument):
        service.summary("2330", top_n=0)
