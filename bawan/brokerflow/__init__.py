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

    dddocr 缺席：零註冊＋一行 warning，永不 raise；存在：lazy wiring（沿
    ``bawan/market_data/history/__init__.py`` 前例——settings→engine→schema→
    service→configure，函式內解析、import 此包永不觸 DB）後委派 ``tools.register_tools``。
    """
    if not brokerflow_extra_available():
        logger.warning(
            "brokerflow tools not registered: brokerflow extra missing "
            "(pip install 'bawan-mcp[brokerflow]')"
        )
        return
    from bawan.platform.config import get_platform_settings
    from bawan.platform.db import create_engine_from_settings, ensure_schema
    from bawan.sources.bsr.client import BsrClient

    from . import tools
    from .service import BrokerFlowService
    from .store import BROKER_FLOW_METADATA

    settings = get_platform_settings()
    engine = create_engine_from_settings(settings.database)
    # Schema 為冪等 DDL；註冊是伺服器啟動時的同步 contexts——沒有事件迴圈可
    # offload（price_history 的 asyncio.to_thread 前例適用 async service；brokerflow
    # service 為 sync def、由 FastMCP thread-offload）。
    ensure_schema(engine, BROKER_FLOW_METADATA)
    # registry 傳入的 ``client`` 是 TWSEAPIClient（此域不使用、原樣轉給 tools 層）；
    # BSR client 在 wiring 時構建——ddddocr 由 BsrClient 內部 lazy import（OCR 實例
    # process 級 cache）。
    tools.configure(BrokerFlowService(engine, BsrClient()))
    tools.register_tools(registrar, client)
