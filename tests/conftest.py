from urllib.parse import urlparse

import httpx
import pytest
import requests

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "offline: unit/contract test that must not hit a live API"
    )


@pytest.fixture(autouse=True)
def block_network(monkeypatch, request):
    if request.node.get_closest_marker("integration"):
        yield                      # live test: do NOT patch — upstream access allowed
        return
    original = requests.Session.request

    def guarded(self, method, url, *args, **kwargs):
        host = urlparse(url).hostname or ""
        if host not in _ALLOWED_HOSTS:
            raise AssertionError(f"blocked live network call to {url} in offline tests")
        return original(self, method, url, *args, **kwargs)

    monkeypatch.setattr(requests.Session, "request", guarded)

    # httpx: guard only real network transports (default HTTPTransport); explicitly
    # injected offline transports (MockTransport etc.) are already offline by design.
    original_httpx_send = httpx.Client.send
    original_httpx_asend = httpx.AsyncClient.send

    def guarded_httpx_send(self, req, *args, **kwargs):
        if isinstance(self._transport_for_url(req.url), httpx.HTTPTransport):
            host = urlparse(str(req.url)).hostname or ""
            if host not in _ALLOWED_HOSTS:
                raise AssertionError(
                    f"blocked live network call to {req.url} in offline tests"
                )
        return original_httpx_send(self, req, *args, **kwargs)

    async def guarded_httpx_asend(self, req, *args, **kwargs):
        if isinstance(self._transport_for_url(req.url), httpx.HTTPTransport):
            host = urlparse(str(req.url)).hostname or ""
            if host not in _ALLOWED_HOSTS:
                raise AssertionError(
                    f"blocked live network call to {req.url} in offline tests"
                )
        return await original_httpx_asend(self, req, *args, **kwargs)

    monkeypatch.setattr(httpx.Client, "send", guarded_httpx_send)
    monkeypatch.setattr(httpx.AsyncClient, "send", guarded_httpx_asend)
    yield
