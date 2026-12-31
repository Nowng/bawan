"""BSR 一般交易Clause CSV parser unit tests — offline, fixture-based.

Specs: bawan.sources.bsr.parser.normal-csv-structure / .format-guard
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.1
Real-world structure (probed 2026-12-31, committed fixture
tests/fixtures/bsr/branch_normal_2330.csv): UTF-8 BOM + CRLF; line 1 company
title; line 2 stock-code marker row — real BSR files use ``股票代碼,"NNNN"``
(the design-C3 inline fixture below uses ``公司代號``; the parser accepts both);
line 3 header with two parallel 5-column groups (序號,券商,價格,買進股數,賣出股數)
separated by an empty column; data rows fully quoted; 分點欄 = code + U+3000
fullwidth spaces + name (or code directly abutting a CJK name, e.g. ``9B2Z台新安南``).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

from bawan.platform.errors import UpstreamFormatError
from bawan.sources.bsr.parser import parse_normal_csv

HEADER = "序號,券商,價格,買進股數,賣出股數,,序號,券商,價格,買進股數,賣出股數"

CSV_2330 = (
    "\ufeff測試投資開發股份有限公司\r\n"
    '公司代號,="2330"\r\n'
    f"{HEADER}\r\n"
    '"1","1020\u3000\u3000京Z分公司","2130.00","130","10",,"2","1020\u3000\u3000京Z分公司","2135.00","2171","2180"\r\n'
    '"3","9B2Z台新安南","2140.00","1,234","0",,\r\n'
)


def test_row_count_equals_data_rows_times_column_groups() -> None:
    # 第一筆資料列左右兩組齐备 → 2 筆；第二筆右組空 → 1 筆；共 3 筆。
    rows = parse_normal_csv(CSV_2330, "2330")
    assert len(rows) == 3


def test_stock_id_from_line2_and_trade_date_left_to_service() -> None:
    rows = parse_normal_csv(CSV_2330, "2330")
    assert all(r.stock_id == "2330" for r in rows)
    # trade_date 由 service 歸屬日填入，parser 不填。
    assert all(r.trade_date is None for r in rows)


def test_branch_code_name_split_and_fullwidth_normalization() -> None:
    rows = parse_normal_csv(CSV_2330, "2330")
    left, right, single = rows
    # code + U+3000×2 + name → code/name 拆分、全角空格去除。
    assert (left.branch_code, left.branch_name) == ("1020", "京Z分公司")
    assert (right.branch_code, right.branch_name) == ("1020", "京Z分公司")
    # code 直接相連 CJK name（無空格）→ 照樣拆分。
    assert (single.branch_code, single.branch_name) == ("9B2Z", "台新安南")


def test_internal_fullwidth_runs_collapse_to_single_halfwidth_space() -> None:
    csv_text = (
        f'公司標題\r\n公司代號,="2330"\r\n{HEADER}\r\n'
        '"1","1020\u3000\u3000京A\u3000\u3000分公司","2130.00","10","20",,\r\n'
    )
    rows = parse_normal_csv(csv_text, "2330")
    assert rows[0].branch_name == "京A 分公司"


def test_price_is_decimal_and_shares_are_int_with_thousands_separators() -> None:
    rows = parse_normal_csv(CSV_2330, "2330")
    left, _, single = rows
    assert left.price == Decimal("2130.00")
    assert (left.buy_shares, left.sell_shares) == (130, 10)
    assert single.price == Decimal("2140.00")
    # "1,234" defensively 去千分位逗號。
    assert single.buy_shares == 1234
    assert single.sell_shares == 0


def test_each_full_data_row_yields_left_and_right_records() -> None:
    csv_text = (
        f'公司標題\r\n公司代號,="2330"\r\n{HEADER}\r\n'
        '"1","1020京A","2130.00","10","20",,"2","1020京A","2135.00","30","40"\r\n'
    )
    rows = parse_normal_csv(csv_text, "2330")
    assert len(rows) == 2
    assert rows[0].price == Decimal("2130.00")
    assert rows[1].price == Decimal("2135.00")
    assert (rows[1].buy_shares, rows[1].sell_shares) == (30, 40)


def test_empty_rows_are_skipped() -> None:
    csv_text = (
        f'公司標題\r\n公司代號,="2330"\r\n{HEADER}\r\n'
        '"1","1020京A","2130.00","10","20",,\r\n'
        "\r\n"
        '"","","","","","","","","","",""\r\n'
        '"2","2222其他券商","2150.00","5","6",,\r\n'
    )
    rows = parse_normal_csv(csv_text, "2330")
    assert [r.branch_code for r in rows] == ["1020", "2222"]


def test_stock_code_mismatch_raises_format_error() -> None:
    with pytest.raises(UpstreamFormatError):
        parse_normal_csv(CSV_2330, "2317")


def test_missing_stock_code_row_raises_format_error() -> None:
    csv_text = f"{HEADER}\r\n"
    with pytest.raises(UpstreamFormatError):
        parse_normal_csv(csv_text, "2330")


def test_real_stock_code_marker_is_accepted() -> None:
    # Real BSR files (probed 2026-12-31) use 股票代碼 as the line-2 marker;
    # the design-C3 inline fixture uses 公司代號 — the parser accepts both.
    csv_text = (
        f'公司標題\r\n股票代碼,"2330"\r\n{HEADER}\r\n'
        '"1","1020京A","2130.00","10","20",,\r\n'
    )
    rows = parse_normal_csv(csv_text, "2330")
    assert [(r.branch_code, r.buy_shares) for r in rows] == [("1020", 10)]


def test_fixture_real_2330_file_parses() -> None:
    # design §7: the probed real file is committed as a fixture (R1 baseline).
    fixture = Path(__file__).resolve().parents[1] / "fixtures" / "bsr" / "branch_normal_2330.csv"
    rows = parse_normal_csv(fixture.read_text(encoding="utf-8-sig"), "2330")
    assert len(rows) == 6778
    assert len({r.branch_code for r in rows}) == 809
    assert all(r.stock_id == "2330" for r in rows)
    assert (rows[0].branch_code, rows[0].price) == ("1020", Decimal("2130.00"))


def test_second_stock_section_raises_format_error() -> None:
    csv_text = (
        f'公司標題\r\n公司代號,="2330"\r\n{HEADER}\r\n'
        '"1","1020京A","2130.00","10","20",,\r\n'
        f'公司代號,="2330"\r\n{HEADER}\r\n'
        '"1","1020京A","2130.00","10","20",,\r\n'
    )
    with pytest.raises(UpstreamFormatError):
        parse_normal_csv(csv_text, "2330")


def test_unparseable_branch_field_raises_format_error() -> None:
    csv_text = (
        f'公司標題\r\n公司代號,="2330"\r\n{HEADER}\r\n"1","無代號分點","2130.00","10","20",,\r\n'
    )
    with pytest.raises(UpstreamFormatError):
        parse_normal_csv(csv_text, "2330")
