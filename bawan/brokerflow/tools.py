"""brokerflow MCP tools (specs ``bawan.brokerflow.tools.ranking-contract``、
``bawan.brokerflow.tools.summary-contract``、``bawan.brokerflow.tools.no-data-semantics``).

薄委派給 ``BrokerFlowService``（行為已由 service 層測試覆蓋）；tool 層只負責
註冊慣例與錯誤映射：

- 裸名 ``get_broker_branch_ranking``／``get_broker_branch_summary``（沿 ``get_broker_*``
  家族、無既有衝突），read-only annotations（``{"read_only_hint": True}`` 沿
  price_history 前例）。
- 未 configure → ``ToolError``（price_history 的 ``configure(service) was not called``
  前例訊息格式）。
- ``InvalidArgument`` 保留使用者訊息（無「查詢失敗」泛 prefix）；其他例外經
  ``@handle_api_errors`` 映射；``no_data`` 是正常回傳值、永不 ToolError。
- sync ``def`` 工具（analyst/tools.py 前例）：service 為同步 SQLAlchemy，
  FastMCP 自動 thread-offload，不阻塞事件迴圈。
"""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from bawan.platform.decorators import handle_api_errors

if TYPE_CHECKING:
    from bawan.brokerflow.service import BrokerFlowService
    from bawan.platform.registry import ToolRegistrar
    from bawan.sources.bsr.client import BsrClient

logger = logging.getLogger(__name__)

__all__ = [
    "configure",
    "get_broker_branch_ranking",
    "get_broker_branch_summary",
    "register_tools",
]

_READ_ONLY_ANNOTATIONS = {"read_only_hint": True}

_service: BrokerFlowService | None = None


def configure(service: BrokerFlowService | None) -> None:
    """Wire the module-level service instance every tool function calls through."""
    global _service
    _service = service


def _require_service() -> BrokerFlowService:
    if _service is None:
        raise RuntimeError("bawan.brokerflow.tools: configure(service) was not called")
    return _service


@handle_api_errors()
def get_broker_branch_ranking(
    stock_id: str,
    trade_date: str | None = None,
    top_n: int = 20,
    sort_by: str = "buy_shares",
) -> dict[str, Any]:
    """券商分點買賣排行（BSR 分點日報表；集中市場上市 4 碼代號、上櫃尚未支援）。

    未指定 ``trade_date`` 時取今日歸屬日（16:00 Asia/Taipei cutoff）按需抓取入庫；
    explicit 日＝歸屬日時亦按需抓取入庫；真實過去日僅供 store——BSR 無歷史查詢，
    未覆蓋日明確報錯、不靜默 fallback。

    Args:
        stock_id: 4 碼數字代號（上市）
        trade_date: 指定營業日 YYYY-MM-DD／YYYYMMDD（選填）
        top_n: 取前幾名分點（1..100、預設 20）
        sort_by: 排序欄位 buy_shares／sell_shares／net_shares（預設 buy_shares）

    Returns:
        {"status": "success", "stock_id", "trade_date", "sort_by",
         "coverage": {"fetched_at", "note"},
         "rows": [{"rank", "branch_code", "branch_name", "buy_shares", "sell_shares",
         "net_shares", "buy_amount", "sell_amount"}]}；
        查無資料：{"status": "no_data", "stock_id", "trade_date", "message"}
    """
    return _require_service().ranking(stock_id, trade_date=trade_date, top_n=top_n, sort_by=sort_by)


@handle_api_errors()
def get_broker_branch_summary(
    stock_id: str,
    days: int = 5,
    top_n: int = 30,
) -> dict[str, Any]:
    """券商分點 N 日買賣摘要（跨日彙總；先確保今日歸屬日資料入庫）。

    今日抓取失敗但 store 有歷史資料 → 降級服務＋note「今日資料更新失敗」；
    store 完全無資料 → 明確報錯。``coverage_note`` 誠實標注實際覆蓋日數
    （歷史自首次使用日起累積、BSR 無歷史查詢）。

    Args:
        stock_id: 4 碼數字代號（上市）
        days: 摘要視窗日數（1..60、預設 5）
        top_n: 取前幾名分點（1..100、預設 30）

    Returns:
        {"status": "success", "stock_id",
         "window": {"requested_days", "dates_present", "first_date", "last_date"},
         "coverage_note",
         "rows": [{"branch_code", "branch_name", "total_buy_shares", "total_sell_shares",
         "net_shares", "active_days", "buy_amount", "sell_amount"}]}；
        冷啟動無資料：{"status": "no_data", "stock_id", "window", "coverage_note",
        "rows": []}
    """
    return _require_service().summary(stock_id, days=days, top_n=top_n)


def register_tools(registrar: ToolRegistrar, client: BsrClient | None = None) -> None:
    """Register the two brokerflow tools under bare ``get_broker_*`` names.

    ``client`` accepted per the bawan convention (``register_tools(registrar, client)``)
    and ignored — the BSR client lives inside the configured service.
    """
    registrar.tool(name=get_broker_branch_ranking.__name__, annotations=_READ_ONLY_ANNOTATIONS)(
        get_broker_branch_ranking
    )
    registrar.tool(name=get_broker_branch_summary.__name__, annotations=_READ_ONLY_ANNOTATIONS)(
        get_broker_branch_summary
    )
