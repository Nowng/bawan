"""Persistence for BSR 券商分點買賣日報表 rows (table ``broker_branch_flow``).

Domain-local MetaData per spec ``bawan.brokerflow.store.broker-branch-flow``
(design §6.2): UNIQUE(trade_date, stock_id, branch_code, price) plus
INDEX(stock_id, trade_date). Upsert follows the
bawan/market_data/price_history_store.py pattern — SQLite/PostgreSQL resolve
conflicts in-database (dialect-specific insert); other backends fall back to a
savepoint race guard. No generation CAS: last write wins per key.

``fetched_at`` is stored as naive UTC (the SQLite DateTime formatter drops
offsets, so aware datetimes are normalised here).
"""

from __future__ import annotations

from datetime import UTC, date, datetime
from typing import cast

from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    DateTime,
    Index,
    Integer,
    MetaData,
    Numeric,
    String,
    Table,
    UniqueConstraint,
    func,
    insert,
    select,
    update,
)
from sqlalchemy.dialects.postgresql import insert as pg_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from bawan.brokerflow.types import BranchFlowRow

BROKER_FLOW_METADATA = MetaData()

BROKER_FLOW = Table(
    "broker_branch_flow",
    BROKER_FLOW_METADATA,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column("trade_date", Date, nullable=False),
    Column("stock_id", String(4), nullable=False),
    Column("branch_code", String(8), nullable=False),
    Column("branch_name", String(64), nullable=False),
    Column("price", Numeric(10, 2), nullable=False),
    Column("buy_shares", BigInteger, nullable=False),
    Column("sell_shares", BigInteger, nullable=False),
    Column("fetched_at", DateTime, nullable=False),
    UniqueConstraint(
        "trade_date",
        "stock_id",
        "branch_code",
        "price",
        name="uq_broker_branch_flow_key",
    ),
    Index("ix_broker_branch_flow_stock_date", "stock_id", "trade_date"),
)

_KEY_COLUMNS = ("trade_date", "stock_id", "branch_code", "price")
_OVERWRITE_COLUMNS = ("branch_name", "buy_shares", "sell_shares", "fetched_at")


def _normalize_fetched_at(value: datetime) -> datetime:
    """Return ``value`` as naive UTC so every backend stores the same instant."""
    if value.tzinfo is not None:
        return value.astimezone(UTC).replace(tzinfo=None)
    return value


def upsert_branch_flow_rows(
    session: Session, rows: list[BranchFlowRow], fetched_at: datetime
) -> int:
    """Idempotently upsert parsed rows; return the number of distinct keys.

    ``trade_date`` must already be attributed (ISO string) by the caller —
    the parser leaves it ``None`` and the service attributes it. Duplicate
    keys within one batch resolve last-wins, mirroring
    :func:`bawan.market_data.price_history_store.write_price_bars`.
    """
    if not rows:
        return 0
    stamped = _normalize_fetched_at(fetched_at)
    payloads: dict[tuple[date, str, str, object], dict[str, object]] = {}
    for row in rows:
        if row.trade_date is None:
            raise ValueError("BranchFlowRow.trade_date must be attributed before upsert")
        trade_date = date.fromisoformat(row.trade_date)
        key = (trade_date, row.stock_id, row.branch_code, row.price)
        payloads[key] = {
            "trade_date": trade_date,
            "stock_id": row.stock_id,
            "branch_code": row.branch_code,
            "branch_name": row.branch_name,
            "price": row.price,
            "buy_shares": row.buy_shares,
            "sell_shares": row.sell_shares,
            "fetched_at": stamped,
        }
    dialect = session.get_bind().dialect.name
    if dialect in ("sqlite", "postgresql"):
        statement = (sqlite_insert if dialect == "sqlite" else pg_insert)(BROKER_FLOW)
        session.execute(
            statement.on_conflict_do_update(
                index_elements=[BROKER_FLOW.c[name] for name in _KEY_COLUMNS],
                set_={name: statement.excluded[name] for name in _OVERWRITE_COLUMNS},
            ),
            list(payloads.values()),
        )
    else:
        for payload in payloads.values():
            try:
                with session.begin_nested():
                    session.execute(insert(BROKER_FLOW).values(**payload))
            except IntegrityError:
                session.execute(
                    update(BROKER_FLOW)
                    .where(*[BROKER_FLOW.c[name] == payload[name] for name in _KEY_COLUMNS])
                    .values(**{name: payload[name] for name in _OVERWRITE_COLUMNS})
                )
    return len(payloads)


def has_day_data(session: Session, stock_id: str, trade_date: date) -> bool:
    """True when at least one branch-flow row exists for the stock/day."""
    return (
        session.execute(
            select(BROKER_FLOW.c.id)
            .where(
                BROKER_FLOW.c.stock_id == stock_id,
                BROKER_FLOW.c.trade_date == trade_date,
            )
            .limit(1)
        ).first()
        is not None
    )


def read_day_rows(session: Session, stock_id: str, trade_date: date) -> list[BranchFlowRow]:
    """All stored rows for one stock/day, ordered by branch code then price."""
    rows = session.execute(
        select(BROKER_FLOW)
        .where(
            BROKER_FLOW.c.stock_id == stock_id,
            BROKER_FLOW.c.trade_date == trade_date,
        )
        .order_by(BROKER_FLOW.c.branch_code, BROKER_FLOW.c.price)
    ).all()
    return [
        BranchFlowRow(
            trade_date=row.trade_date.isoformat(),
            stock_id=row.stock_id,
            branch_code=row.branch_code,
            branch_name=row.branch_name,
            price=row.price,
            buy_shares=int(row.buy_shares),
            sell_shares=int(row.sell_shares),
        )
        for row in rows
    ]


def read_day_fetched_at(session: Session, stock_id: str, trade_date: date) -> datetime | None:
    """Latest ``fetched_at`` stored for the stock/day (naive UTC), or None.

    Spec ``bawan.brokerflow.tools.ranking-contract``: coverage 區塊必須誠實
    標記資料的實際抓取時間；同一 (stock, day) 可能多次 upsert，取最大值。
    """
    stamp = session.execute(
        select(func.max(BROKER_FLOW.c.fetched_at)).where(
            BROKER_FLOW.c.stock_id == stock_id,
            BROKER_FLOW.c.trade_date == trade_date,
        )
    ).scalar_one_or_none()
    return cast(datetime, stamp) if stamp is not None else None


def read_recent_trade_dates(session: Session, stock_id: str, limit: int) -> list[date]:
    """Most recent trade dates with stored data for the stock, descending."""
    rows = session.execute(
        select(BROKER_FLOW.c.trade_date)
        .where(BROKER_FLOW.c.stock_id == stock_id)
        .group_by(BROKER_FLOW.c.trade_date)
        .order_by(BROKER_FLOW.c.trade_date.desc())
        .limit(limit)
    ).all()
    return [cast(date, row[0]) for row in rows]
