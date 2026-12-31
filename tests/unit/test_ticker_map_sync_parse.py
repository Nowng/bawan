"""T2：ISIN 同步——三 mode 抓取＋cp950 regex 解析（spec bawan.sources.ticker-map.isin-sync）。

fixtures 取自 2026-12-31 真实页面（https://isin.twse.com.tw/isin/C_public.jsp?strMode={2,4,5}），
经 tests/fixtures/ticker_map/ 落盘为 cp950 样本；断言以样本内实际代码为准。
"""

import re
from pathlib import Path
from types import SimpleNamespace

import pytest
import requests

from bawan.sources.ticker_map import sync
from bawan.sources.ticker_map.sync import (
    IsinFetchError,
    IsinParseError,
    fetch_isin_pages,
    parse_isin_table,
)

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "ticker_map"


def _fixture_bytes(mode: int) -> bytes:
    return (FIXTURES / f"strMode{mode}_sample.html").read_bytes()


def _codes(entries) -> set[str]:
    return {e.twse_code for e in entries}


def _row(cells: list[str]) -> str:
    tds = "".join(f"<td bgcolor=#FAFAD2>{c}</td>" for c in cells)
    return f"<tr>{tds}</tr>"


def _section(name: str) -> str:
    return f"<tr><td bgcolor=#FAFAD2><B> {name} <B></td></tr>"


def _patch_get(monkeypatch, responder):
    """monkeypatch sync.requests.get → 記錄 URL 並委派 responder。"""
    calls: list[str] = []

    def fake_get(url: str, **kwargs):
        calls.append(url)
        return responder(url)

    monkeypatch.setattr(sync.requests, "get", fake_get)
    return calls


class TestParseMode2Listed:
    def test_parses_only_stock_etf_innovation(self) -> None:
        entries = parse_isin_table(_fixture_bytes(2), str_mode=2)
        assert _codes(entries) == {
            "1101", "1102", "1103",           # 股票
            "2237", "2254",                   # 創新板
            "00400A", "00401A", "0050", "00636", "006203",  # ETF
        }
        for excluded in ("030001", "030002", "1101B", "020000", "9103", "01001T"):
            assert excluded not in _codes(entries)

    def test_entry_fields_and_yf_suffix(self) -> None:
        entries = parse_isin_table(_fixture_bytes(2), str_mode=2)
        by_code = {e.twse_code: e for e in entries}
        tsmc = by_code["1101"]
        assert tsmc.company_name == "台泥"
        assert tsmc.market == "上市"
        assert tsmc.yf_symbol == "1101.TW"
        assert tsmc.origin == "isin_sync"
        assert tsmc.delisted is False
        assert by_code["0050"].yf_symbol == "0050.TW"


class TestParseMode4Otc:
    def test_parses_only_stock_and_etf(self) -> None:
        entries = parse_isin_table(_fixture_bytes(4), str_mode=4)
        assert _codes(entries) == {"1240", "1259", "1264", "00411A", "006201", "00679B", "00858"}
        for excluded in ("700019", "700020", "020001", "8349A", "01113S", "01114S"):
            assert excluded not in _codes(entries)

    def test_otc_entries_use_twe_suffix(self) -> None:
        entries = parse_isin_table(_fixture_bytes(4), str_mode=4)
        by_code = {e.twse_code: e for e in entries}
        assert by_code["1240"].market == "上櫃"
        assert by_code["1240"].yf_symbol == "1240.TWO"
        assert by_code["00858"].yf_symbol == "00858.TWO"


class TestParseMode5Emerging:
    def test_all_rows_included_as_emerging(self) -> None:
        entries = parse_isin_table(_fixture_bytes(5), str_mode=5)
        assert _codes(entries) == {"1260", "1269", "1271", "1293", "1343", "8359"}
        assert all(e.market == "興櫃" for e in entries)
        assert all(e.yf_symbol.endswith(".TWO") for e in entries)
        by_code = {e.twse_code: e for e in entries}
        assert by_code["8359"].company_name == "錢櫃"


class TestParseErrors:
    """版面改变（TWSE 改版）时必须抛具名例外，由调用方保留旧表。"""

    def test_first_cell_without_fullwidth_space_raises(self) -> None:
        html = "<table>" + _row(["9999台泥", "TW0001", "d", "上市", "業", "c", ""]) + "</table>"
        with pytest.raises(IsinParseError, match="全角空格"):
            parse_isin_table(html, str_mode=2)

    def test_header_only_page_raises(self) -> None:
        header = _row(["有價證券国際證券辨識號碼一覽表", "ISIN", "上市日", "市場", "業", "c", "備註"])
        with pytest.raises(IsinParseError, match="沒有解析到"):
            parse_isin_table("<table>" + header + "</table>", str_mode=2)

    def test_invalid_cp950_bytes_raise(self) -> None:
        bad = b"<table><tr><td>\x80\x81\xfe</td></tr></table>"
        with pytest.raises(IsinParseError, match="cp950"):
            parse_isin_table(bad, str_mode=2)

    def test_odd_column_count_raises(self) -> None:
        html = "<table>" + _row(["只有兩格", "第二格"]) + "</table>"
        with pytest.raises(IsinParseError, match="欄位"):
            parse_isin_table(html, str_mode=2)

    def test_empty_code_raises(self) -> None:
        cells = ["　台泥", "TW0001", "d", "上市", "業", "c", ""]
        html = "<table>" + _section("股票") + _row(cells) + "</table>"
        with pytest.raises(IsinParseError, match="代號"):
            parse_isin_table(html, str_mode=2)


class TestFetchIsinPages:
    def test_fetches_three_modes(self, monkeypatch) -> None:
        def responder(url: str):
            mode = int(re.search(r"strMode=(\d+)", url).group(1))
            return SimpleNamespace(content=_fixture_bytes(mode), raise_for_status=lambda: None)

        calls = _patch_get(monkeypatch, responder)
        result = fetch_isin_pages()
        assert set(result) == {2, 4, 5}
        assert result[2] == _fixture_bytes(2)
        assert len(calls) == 3
        assert all("isin.twse.com.tw" in u for u in calls)

    def test_network_error_wrapped(self, monkeypatch) -> None:
        def responder(url: str):
            raise requests.ConnectionError("boom")

        _patch_get(monkeypatch, responder)
        with pytest.raises(IsinFetchError, match="strMode"):
            fetch_isin_pages()

    def test_http_error_wrapped(self, monkeypatch) -> None:
        def bad_status():
            raise requests.HTTPError("500 Server Error")

        def responder(url: str):
            return SimpleNamespace(content=b"", raise_for_status=bad_status)

        _patch_get(monkeypatch, responder)
        with pytest.raises(IsinFetchError, match="strMode"):
            fetch_isin_pages()

    def test_partial_failure_raises_and_names_mode(self, monkeypatch) -> None:
        def responder(url: str):
            if "strMode=4" in url:
                raise requests.ConnectionError("boom")
            mode = int(re.search(r"strMode=(\d+)", url).group(1))
            return SimpleNamespace(content=_fixture_bytes(mode), raise_for_status=lambda: None)

        _patch_get(monkeypatch, responder)
        with pytest.raises(IsinFetchError, match="strMode=4"):
            fetch_isin_pages()


class TestFetchThenParseChain:
    def test_fetched_bytes_parse_into_entries(self, monkeypatch) -> None:
        def responder(url: str):
            mode = int(re.search(r"strMode=(\d+)", url).group(1))
            return SimpleNamespace(content=_fixture_bytes(mode), raise_for_status=lambda: None)

        _patch_get(monkeypatch, responder)
        pages = fetch_isin_pages(str_modes=(4,))
        entries = parse_isin_table(pages[4], str_mode=4)
        assert _codes(entries) == {"1240", "1259", "1264", "00411A", "006201", "00679B", "00858"}
