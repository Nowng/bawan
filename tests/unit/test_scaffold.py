import pytest


def test_bawan_platform_is_importable():
    import bawan  # noqa: F401
    import bawan.platform  # noqa: F401


def test_offline_harness_blocks_live_network():
    import requests
    with pytest.raises(AssertionError, match="blocked live network"):
        requests.get("https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY")


def test_offline_harness_blocks_live_network_httpx():
    import httpx
    with pytest.raises(AssertionError, match="blocked live network"):
        httpx.get("https://openapi.twse.com.tw/v1/exchangeReport/STOCK_DAY")


def test_offline_harness_allows_localhost_httpx():
    # Guard must not break local/test-server URLs (house pattern: _ALLOWED_HOSTS).
    import httpx
    try:
        httpx.get("http://127.0.0.1:9/unused")
    except AssertionError:
        pytest.fail("localhost must not be blocked by the offline guard")
    except httpx.HTTPError:
        pass  # connection refused etc. is fine — the point is NOT a block assertion
