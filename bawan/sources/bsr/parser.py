"""Parse BSR 券商分點買賣日報表「一般交易」clause CSV into branch flow rows.

Structure (probed 2026-12-30/31, 2330 normal): UTF-8 BOM + CRLF; line 1 company
title; line 2 stock-code marker row — ``股票代碼,="NNNN"`` (real BSR file) or
``公司代號,="NNNN"`` (design C3); line 3 header — two parallel 5-column groups
(序號,券商,價格,買進股數,賣出股數) separated by an empty column; data rows
fully quoted. One data row yields up to two records (left group cols 0-4,
right group cols 6-10) — the same branch may appear at several price levels.

Specs: bawan.sources.bsr.parser.normal-csv-structure / .format-guard
"""

from __future__ import annotations

import csv
import io
import logging
import re
from decimal import Decimal, InvalidOperation

from bawan.brokerflow.types import BranchFlowRow
from bawan.platform.errors import UpstreamFormatError

logger = logging.getLogger(__name__)

_SECTION_MARKERS = ("股票代碼", "公司代號")  # real BSR file vs design-C3 fixture — accept both
_BRANCH_FIELD_RE = re.compile(r"^([0-9A-Za-z]+)\s*(.*)$")
_STOCK_CODE_RE = re.compile(r"\d{4}")
_FULLWIDTH_RUN_RE = re.compile(r"\u3000+")

# Column indexes within a data row (0-based).
_LEFT_BRANCH, _LEFT_PRICE, _LEFT_BUY, _LEFT_SELL = 1, 2, 3, 4
_RIGHT_BRANCH, _RIGHT_PRICE, _RIGHT_BUY, _RIGHT_SELL = 7, 8, 9, 10


def parse_normal_csv(raw: str, expected_stock_id: str) -> list[BranchFlowRow]:
    """Parse one BSR normal-transaction CSV payload for a single stock.

    Raises :class:`UpstreamFormatError` when the stock code on line 2 does not
    match ``expected_stock_id``, a second stock section appears (v1 supports a
    single stock per payload), the code row is missing, or a field is
    unparseable. Empty rows and non-data rows (title/header/marker) are skipped.
    """
    rows = _to_rows(raw)
    stock_id = _extract_stock_id(rows, expected_stock_id)
    records: list[BranchFlowRow] = []
    for row in rows:
        cells = [cell.strip() for cell in row]
        if not cells or not cells[0].isdigit():
            continue  # title / header / section marker / empty row
        for group in (
            (_LEFT_BRANCH, _LEFT_PRICE, _LEFT_BUY, _LEFT_SELL),
            (_RIGHT_BRANCH, _RIGHT_PRICE, _RIGHT_BUY, _RIGHT_SELL),
        ):
            record = _parse_group(cells, *group, stock_id)
            if record is not None:
                records.append(record)
    return records


def _to_rows(raw: str) -> list[list[str]]:
    text = raw.lstrip("\ufeff").replace("\r\n", "\n").replace("\r", "\n")
    return list(csv.reader(io.StringIO(text)))


def _cell(cells: list[str], idx: int) -> str:
    return cells[idx] if idx < len(cells) else ""


def _extract_stock_id(rows: list[list[str]], expected_stock_id: str) -> str:
    markers = [row for row in rows if row and row[0].strip() in _SECTION_MARKERS]
    if not markers:
        marker_names = "/".join(_SECTION_MARKERS)
        logger.error("BSR CSV 缺少股票代號列（%s）", marker_names)
        raise UpstreamFormatError(f"BSR CSV 缺少股票代號列（{marker_names}）")
    if len(markers) > 1:
        logger.error("BSR CSV 出現第二個股票 section（%d 個股票代號列）", len(markers))
        raise UpstreamFormatError(
            f"BSR CSV 出現第二個股票 section（{len(markers)} 個股票代號列；v1 僅支援單股單 section）"
        )
    joined = ",".join(cell.strip() for cell in markers[0])
    match = _STOCK_CODE_RE.search(joined)
    if match is None:
        logger.error("BSR 股票代號列無法抽出 4 碼代號: %r", joined)
        raise UpstreamFormatError(f"BSR 股票代號列無法抽出 4 碼代號: {joined!r}")
    code = match.group(0)
    if code != expected_stock_id:
        logger.error("BSR 股票代號不符: CSV=%s expected=%s", code, expected_stock_id)
        raise UpstreamFormatError(f"BSR 股票代號不符: CSV={code}、expected={expected_stock_id}")
    return code


def _parse_group(
    cells: list[str],
    branch_idx: int,
    price_idx: int,
    buy_idx: int,
    sell_idx: int,
    stock_id: str,
) -> BranchFlowRow | None:
    branch_field = _cell(cells, branch_idx)
    if not branch_field:
        return None  # empty column group (odd branch count)
    match = _BRANCH_FIELD_RE.match(branch_field)
    if match is None:
        logger.error("BSR 分點欄位無法解析: %r", branch_field)
        raise UpstreamFormatError(f"BSR 分點欄位無法解析: {branch_field!r}")
    return BranchFlowRow(
        trade_date=None,  # service attributes the trading day
        stock_id=stock_id,
        branch_code=match.group(1),
        branch_name=_FULLWIDTH_RUN_RE.sub(" ", match.group(2)).strip(),
        price=_parse_price(_cell(cells, price_idx), branch_field),
        buy_shares=_parse_shares(_cell(cells, buy_idx)),
        sell_shares=_parse_shares(_cell(cells, sell_idx)),
    )


def _parse_price(raw: str, branch_field: str) -> Decimal:
    try:
        return Decimal(raw)
    except InvalidOperation:
        logger.error("BSR 價格欄位無法解析: %r（分點 %r）", raw, branch_field)
        raise UpstreamFormatError(f"BSR 價格欄位無法解析: {raw!r}（分點 {branch_field}）") from None


def _parse_shares(raw: str) -> int:
    cleaned = raw.replace(",", "")  # defensively drop thousands separators
    if not cleaned:
        return 0
    try:
        return int(cleaned)
    except ValueError:
        logger.error("BSR 股數欄位無法解析: %r", raw)
        raise UpstreamFormatError(f"BSR 股數欄位無法解析: {raw!r}") from None
