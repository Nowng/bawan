"""Shared types for the brokerflow domain (bottom layer — imported by store/service/tools).

Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.2
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class BranchFlowRow:
    """One branch × price-level record of BSR 券商分點買賣日報表.

    ``trade_date`` is the attributed trading day (Asia/Taipei); the BSR parser
    leaves it ``None`` — :mod:`bawan.brokerflow.service` attributes it on upsert.
    """

    trade_date: str | None
    stock_id: str
    branch_code: str
    branch_name: str
    price: Decimal
    buy_shares: int
    sell_shares: int
