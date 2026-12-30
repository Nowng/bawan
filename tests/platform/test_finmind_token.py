"""Tech-debt 0.6：共享 FINMIND token resolver（bawan/platform/finmind_token.py）。

合并前research config 與 derivatives options live_source 各自讀
``FINMIND_API_TOKEN`` 環境變數；合并後單一 resolver 回傳 ``SecretStr``，
call site 自行 unwrap。本測試 pin 住解析語意（零行為變更）：
set→strip 後 SecretStr、unset→None、空白→None。
"""

import pytest
from pydantic import SecretStr

from bawan.platform.finmind_token import resolve_finmind_token


def test_set_returns_stripped_secret(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("FINMIND_API_TOKEN", "  tok123  ")
    result = resolve_finmind_token()
    assert isinstance(result, SecretStr)
    assert result.get_secret_value() == "tok123"


def test_unset_returns_none(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("FINMIND_API_TOKEN", raising=False)
    assert resolve_finmind_token() is None


def test_blank_returns_none(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv("FINMIND_API_TOKEN", "   ")
    assert resolve_finmind_token() is None
