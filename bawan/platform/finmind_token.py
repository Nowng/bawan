"""Tech-debt 0.6：FINMIND API token 的單一共享 resolver。

合并前 ``bawan/research/config.py`` 與 ``bawan/derivatives/options/live_source.py``
各自讀 ``FINMIND_API_TOKEN`` 環境變數（一份回 ``SecretStr``、一份回 raw ``str``）。
此模組為唯一解析點：read → strip → 非空包 ``SecretStr``、否則 ``None``——
解析語意與合并前完全一致（零行為變更）。需要 raw 字串的 call site 自行
``get_secret_value()`` unwrap；``SecretStr`` 確保 log/repr 不洩漏 token。

Spec: ``bawan.tech-debt.p0.unify-finmind-resolver``。
"""

from __future__ import annotations

import os

from pydantic import SecretStr

_TOKEN_ENV = "FINMIND_API_TOKEN"


def resolve_finmind_token() -> SecretStr | None:
    """Resolve ``FINMIND_API_TOKEN`` from the environment.

    Returns ``None`` when unset or blank (after strip); otherwise a
    ``SecretStr`` wrapping the stripped value.
    """
    raw = os.environ.get(_TOKEN_ENV, "").strip()
    return SecretStr(raw) if raw else None
