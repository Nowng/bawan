"""Unit tests for the STOCK_DAY source client (bawan/sources/twse/stock_day.py).

Faithful port of TWSEMCPServer/sources/twse/stock_day.py. Offline: the stub client replays the
canned reply from tests/fixtures/twse/stock_day.json (built from the module docstring's example,
plus a "--" day with no trade). Spec: bawan.marketdata.stock-day.
"""
import json
from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
import requests

from bawan.platform.errors import DeadlineExceeded, UpstreamFormatError, UpstreamUnavailable
from bawan.sources.caching import month_cache_ttl
from bawan.sources.twse.stock_day import (
    STOCK_DAY_URL,
    StockDayMonth,
    StockDayRow,
    stock_day_month,
)

_FIXTURES = Path(__file__).resolve().parent.parent / "fixtures" / "twse"


def _fixture(name: str) -> dict:
    return json.loads((_FIXTURES / name).read_text(encoding="utf-8"))


class _StubClient:
    """Minimal stand-in for TWSEAPIClient recording calls and replaying canned replies."""

    def __init__(self, resp):
        self._resp = resp
        self.calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        return self._resp


class _ScriptedClient:
    """Replays a script of replies/exceptions per call; the last entry repeats when exhausted."""

    def __init__(self, script):
        self._script = list(script)
        self.calls = []

    def fetch_json(self, url, params=None, timeout=None, headers=None, json_body=None, cache_ttl=0):
        self.calls.append({"url": url, "params": params, "cache_ttl": cache_ttl})
        item = self._script[min(len(self.calls) - 1, len(self._script) - 1)]
        if isinstance(item, BaseException):
            raise item
        return item


@pytest.fixture(autouse=True)
def _sleep_recorder(monkeypatch):
    """Keep retry backoff out of real time; tests that care inspect the recorded delays."""
    sleeps = []
    monkeypatch.setattr("time.sleep", lambda s: sleeps.append(s))
    return sleeps


# --- happy path ------------------------------------------------------------------------

def test_stock_day_month_parses_the_fixture():
    client = _StubClient(_fixture("stock_day.json"))
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert report.code == "2330"
    assert report.name == "台積電"
    assert report.title == "115年09月 2330 台積電           各日成交資訊"
    traded, untraded = report.rows
    assert traded == StockDayRow(
        day=date(2026, 9, 1), volume=31855287, value=77463413685,
        open=Decimal("2395.00"), high=Decimal("2440.00"), low=Decimal("2390.00"),
        close=Decimal("2440.00"), change="+35.00", transactions=65271)
    # a day without a trade: prices/volume/transactions are None, change kept as published
    assert untraded.day == date(2026, 9, 2)
    assert (untraded.volume, untraded.value, untraded.transactions) == (None, None, None)
    assert (untraded.open, untraded.high, untraded.low, untraded.close) == (None, None, None, None)
    assert untraded.change == " 0.00"


def test_request_shape():
    client = _StubClient(_fixture("stock_day.json"))
    stock_day_month(client, "2330", 2026, 9)
    call = client.calls[0]
    assert call["url"] == STOCK_DAY_URL
    assert call["params"] == {"response": "json", "stockNo": "2330", "date": "20260901"}
    assert call["cache_ttl"] == month_cache_ttl(2026, 9)


# --- edge cases -------------------------------------------------------------------------

def test_unlisted_code_or_quiet_month_is_none():
    client = _StubClient({"stat": "很抱歉，沒有符合條件的資料!"})
    assert stock_day_month(client, "9999", 2026, 9) is None


def test_empty_data_is_none():
    assert stock_day_month(_StubClient({"stat": "OK", "data": []}), "2330", 2026, 9) is None


def test_non_object_reply_is_an_error():
    with pytest.raises(UpstreamFormatError, match="STOCK_DAY"):
        stock_day_month(_StubClient(["not", "an", "object"]), "2330", 2026, 9)


def test_changed_date_column_is_an_error():
    reply = _fixture("stock_day.json")
    reply["data"][0][0] = "2026-09-01"  # not the ROC "115/09/01" form
    with pytest.raises(UpstreamFormatError, match="日期格式已變更"):
        stock_day_month(_StubClient(reply), "2330", 2026, 9)


def test_title_without_the_code_names_nothing():
    reply = _fixture("stock_day.json")
    reply["title"] = "115年09月 9999 某公司           各日成交資訊"
    assert stock_day_month(_StubClient(reply), "2330", 2026, 9).name == ""


# --- failed-month retry/backoff (bawan.tech-debt.p5.monthly-fetch-robustness) --------------

# Live-probed TWSE answers (2026-12-31) for legitimately empty months; the date embedded in
# the third message moves with the data boundary, so matching must be on substrings.
_NO_DATA_PROBE_STATS = [
    {"stat": "很抱歉，沒有符合條件的資料!", "data": []},         # unlisted code
    {"stat": "查詢日期大於今日，請重新查詢!", "data": []},        # future month
    {"stat": "查詢日期小於99年1月4日，請重新查詢!", "data": []},  # before the 2010-01-04 boundary
]


@pytest.mark.parametrize("reply", _NO_DATA_PROBE_STATS)
def test_probe_confirmed_no_data_reply_is_none_without_retry(reply):
    client = _ScriptedClient([reply])
    assert stock_day_month(client, "2330", 2026, 9) is None
    assert len(client.calls) == 1  # a legitimate empty month: nothing to retry


def test_unknown_stat_raises_after_retries(_sleep_recorder):
    bad = {"stat": "系統維護中，請稍後再試", "data": []}
    client = _ScriptedClient([bad])
    with pytest.raises(UpstreamFormatError, match="異常 stat"):
        stock_day_month(client, "2330", 2026, 9)
    assert len(client.calls) == 3
    assert _sleep_recorder == [1.0, 2.0]
    # first attempt uses the normal month TTL; retries bypass the (possibly poisoned) cache
    assert client.calls[0]["cache_ttl"] == month_cache_ttl(2026, 9)
    assert client.calls[1]["cache_ttl"] == 0
    assert client.calls[2]["cache_ttl"] == 0


def test_retry_recovers_after_transient_failures(_sleep_recorder):
    bad = {"stat": "系統維護中，請稍後再試", "data": []}
    client = _ScriptedClient([bad, bad, _fixture("stock_day.json")])
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert len(client.calls) == 3
    assert _sleep_recorder == [1.0, 2.0]


def test_transport_timeout_is_retried(_sleep_recorder):
    client = _ScriptedClient([requests.Timeout(), requests.Timeout(), _fixture("stock_day.json")])
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert len(client.calls) == 3


def test_bare_connection_error_is_retried(_sleep_recorder):
    # plain requests.ConnectionError — NOT the UpstreamUnavailable subclass — is retryable
    client = _ScriptedClient([requests.ConnectionError("dns"), _fixture("stock_day.json")])
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert len(client.calls) == 2


def test_html_body_json_error_is_retried(_sleep_recorder):
    err = json.JSONDecodeError("Expecting value", "<html>maintenance</html>", 0)
    client = _ScriptedClient([err, _fixture("stock_day.json")])
    report = stock_day_month(client, "2330", 2026, 9)
    assert isinstance(report, StockDayMonth)
    assert len(client.calls) == 2


def test_breaker_open_is_never_retried():
    # UpstreamUnavailable subclasses requests.ConnectionError: the guard must win the match
    client = _ScriptedClient([UpstreamUnavailable("circuit open")])
    with pytest.raises(UpstreamUnavailable):
        stock_day_month(client, "2330", 2026, 9)
    assert len(client.calls) == 1


def test_deadline_exceeded_is_never_retried():
    client = _ScriptedClient([DeadlineExceeded("budget spent")])
    with pytest.raises(DeadlineExceeded):
        stock_day_month(client, "2330", 2026, 9)
    assert len(client.calls) == 1
