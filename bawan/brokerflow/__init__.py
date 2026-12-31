"""bawan.brokerflow — 券商分點買賣日報表 (broker branch daily flow) domain.

資料來源：BSR（證交所法人商資訊站, bsr.twse.com.tw）券商分點買賣日報表 —
ASP.NET WebForms＋驗證碼保護的 CSV 下載；按需抓取、本地快取累積（一般交易模式
只有最新營業日，無歷史可回填）。

**Availability contract**（spec ``bawan.brokerflow.availability-contract``）：
``[brokerflow]`` extra（ddddocr）為選配。缺席時 import 此包必須永遠成功、
註冊零工具、只 log 一行清晰 warning — 永不 raise（仿 bawan/scheduler/tools.py
前例）。

Layers（import-linter contract 14 "Bawan brokerflow layers are
forward-only"）：``tools → service → store → types``。
"""

from __future__ import annotations

import importlib.util
import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar
    from bawan.sources.bsr.client import BsrClient

logger = logging.getLogger(__name__)

__all__ = ["brokerflow_extra_available", "register_tools"]


def brokerflow_extra_available() -> bool:
    """True when the ``[brokerflow]`` extra (ddddocr) is importable."""
    return importlib.util.find_spec("ddddocr") is not None


def register_tools(registrar: ToolRegistrar, client: BsrClient | None = None) -> None:
    """Register brokerflow tools — availability-gated（設計文件 §availability）。

    dddocr 缺席：零註冊＋一行 warning，永不 raise；存在：委派 ``tools.register_tools``。
    """
    if not brokerflow_extra_available():
        logger.warning(
            "brokerflow tools not registered: brokerflow extra missing "
            "(pip install 'bawan-mcp[brokerflow]')"
        )
        return
    from . import tools

    tools.register_tools(registrar, client)
