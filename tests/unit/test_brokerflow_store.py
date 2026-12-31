"""Store-layer tests for ``broker_branch_flow`` persistence (T4).

Specs: bawan.brokerflow.store.broker-branch-flow
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.2
"""

from datetime import UTC, date, datetime, timedelta, timezone
from decimal import Decimal

import pytest
from sqlalchemy import create_engine, inspect, select
from sqlalchemy.orm import sessionmaker

from bawan.brokerflow.store import (
    BROKER_FLOW,
    BROKER_FLOW_METADATA,
    has_day_data,
    read_day_fetched_at,
    read_day_rows,
    read_recent_trade_dates,
    upsert_branch_flow_rows,
)
from bawan.brokerflow.types import BranchFlowRow
from bawan.platform.db import ensure_schema

_TRADE_DAY = date(2026, 12, 30)
_FETCHED_AT = datetime(2026, 12, 31, 8, 0, tzinfo=UTC)


@pytest.fixture()
def engine():
    eng = create_engine("sqlite://")
    ensure_schema(eng, BROKER_FLOW_METADATA)
    yield eng
    eng.dispose()


def _row(
    branch_code: str,
    branch_name: str,
    price: str,
    buy_shares: int,
    sell_shares: int,
    trade_date: date | None = _TRADE_DAY,
) -> BranchFlowRow:
    return BranchFlowRow(
        trade_date=trade_date.isoformat() if trade_date is not None else None,
        stock_id="2330",
        branch_code=branch_code,
        branch_name=branch_name,
        price=Decimal(price),
        buy_shares=buy_shares,
        sell_shares=sell_shares,
    )


def test_ensure_schema_creates_table(engine):
    assert "broker_branch_flow" in inspect(engine).get_table_names()


def test_upsert_then_read_day_rows_round_trips(engine):
    rows = [
        _row("1020", "京Z分公司", "2130.00", 130, 10),
        _row("9B2Z", "台新安南", "2140.00", 1234, 0),
    ]
    with sessionmaker(bind=engine)() as session:
        written = upsert_branch_flow_rows(session, rows, _FETCHED_AT)
        session.commit()
        stored = read_day_rows(session, "2330", _TRADE_DAY)
    assert written == 2
    assert [(r.branch_code, r.branch_name) for r in stored] == [
        ("1020", "京Z分公司"),
        ("9B2Z", "台新安南"),
    ]
    first = next(r for r in stored if r.branch_code == "1020")
    assert first.price == Decimal("2130.00")
    assert first.buy_shares == 130
    assert first.sell_shares == 10
    assert first.stock_id == "2330"
    assert first.trade_date == _TRADE_DAY.isoformat()


def test_upsert_same_key_overwrites_shares_and_fetched_at(engine):
    with sessionmaker(bind=engine)() as session:
        upsert_branch_flow_rows(
            session, [_row("1020", "京Z分公司", "2130.00", 130, 10)], _FETCHED_AT
        )
        session.commit()
        later = datetime(2026, 12, 31, 9, 30, tzinfo=UTC)
        upsert_branch_flow_rows(session, [_row("1020", "京Z分公司", "2130.00", 77, 88)], later)
        session.commit()
        stored = read_day_rows(session, "2330", _TRADE_DAY)
        stamp = session.execute(select(BROKER_FLOW.c.fetched_at)).scalar_one()
    assert len(stored) == 1  # idempotent: same key never duplicates
    assert stored[0].buy_shares == 77
    assert stored[0].sell_shares == 88
    assert stamp == datetime(2026, 12, 31, 9, 30)


def test_upsert_same_branch_different_price_levels_are_kept(engine):
    with sessionmaker(bind=engine)() as session:
        upsert_branch_flow_rows(
            session,
            [
                _row("1020", "京Z分公司", "2130.00", 130, 10),
                _row("1020", "京Z分公司", "2135.00", 30, 40),
            ],
            _FETCHED_AT,
        )
        session.commit()
        stored = read_day_rows(session, "2330", _TRADE_DAY)
    assert [(str(r.price), r.buy_shares) for r in stored] == [
        ("2130.00", 130),
        ("2135.00", 30),
    ]


def test_upsert_batch_dedupes_last_wins(engine):
    with sessionmaker(bind=engine)() as session:
        written = upsert_branch_flow_rows(
            session,
            [
                _row("1020", "京Z分公司", "2130.00", 130, 10),
                _row("1020", "京Z分公司", "2130.00", 5, 6),
            ],
            _FETCHED_AT,
        )
        session.commit()
        stored = read_day_rows(session, "2330", _TRADE_DAY)
    assert written == 1
    assert len(stored) == 1
    assert stored[0].buy_shares == 5


def test_upsert_requires_attributed_trade_date(engine):
    with (
        sessionmaker(bind=engine)() as session,
        pytest.raises(ValueError, match="trade_date"),
    ):
        upsert_branch_flow_rows(session, [_row("1020", "京Z", "2130.00", 1, 2, None)], _FETCHED_AT)


def test_has_day_data(engine):
    with sessionmaker(bind=engine)() as session:
        assert has_day_data(session, "2330", _TRADE_DAY) is False
        upsert_branch_flow_rows(session, [_row("1020", "京Z", "2130.00", 1, 2)], _FETCHED_AT)
        session.commit()
        assert has_day_data(session, "2330", _TRADE_DAY) is True
        assert has_day_data(session, "2330", date(2026, 1, 5)) is False


def test_read_day_rows_empty_for_unknown(engine):
    with sessionmaker(bind=engine)() as session:
        assert read_day_rows(session, "2330", _TRADE_DAY) == []


def test_read_recent_trade_dates_descending_with_limit(engine):
    days = [date(2026, 12, 28), date(2026, 12, 29), date(2026, 12, 30)]
    with sessionmaker(bind=engine)() as session:
        for day in days:
            upsert_branch_flow_rows(
                session, [_row("1020", "京Z", "2130.00", 1, 2, trade_date=day)], _FETCHED_AT
            )
        session.commit()
        recent = read_recent_trade_dates(session, "2330", limit=2)
        everything = read_recent_trade_dates(session, "2330", limit=10)
    assert recent == [date(2026, 12, 30), date(2026, 12, 29)]
    assert everything == list(reversed(days))


def test_read_day_fetched_at_returns_latest_fetch(engine):
    later = datetime(2026, 12, 31, 9, 30, tzinfo=UTC)
    with sessionmaker(bind=engine)() as session:
        upsert_branch_flow_rows(session, [_row("1020", "京Z", "2130.00", 130, 10)], _FETCHED_AT)
        session.commit()
        assert read_day_fetched_at(session, "2330", _TRADE_DAY) == datetime(2026, 12, 31, 8, 0)
        upsert_branch_flow_rows(session, [_row("1020", "京Z", "2135.00", 2171, 2180)], later)
        session.commit()
        assert read_day_fetched_at(session, "2330", _TRADE_DAY) == datetime(2026, 12, 31, 9, 30)


def test_read_day_fetched_at_missing_day_returns_none(engine):
    with sessionmaker(bind=engine)() as session:
        assert read_day_fetched_at(session, "2330", date(2020, 1, 1)) is None


def test_fetched_at_normalized_to_naive_utc(engine):
    cst = timezone(timedelta(hours=8))
    with sessionmaker(bind=engine)() as session:
        upsert_branch_flow_rows(
            session,
            [_row("1020", "京Z", "2130.00", 1, 2)],
            datetime(2026, 12, 31, 16, 0, tzinfo=cst),  # 16:00 +08:00 == 08:00 UTC
        )
        session.commit()
        stamp = session.execute(select(BROKER_FLOW.c.fetched_at)).scalar_one()
    assert stamp.tzinfo is None
    assert stamp == datetime(2026, 12, 31, 8, 0)
