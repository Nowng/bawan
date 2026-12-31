"""brokerflow MCP tools（specs ``bawan.brokerflow.tools.ranking-contract``、
``bawan.brokerflow.tools.summary-contract``、``bawan.brokerflow.tools.no-data-semantics``）。

Placeholder：由 T6 填入（get_broker_branch_ranking／get_broker_branch_summary）。
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from bawan.platform.registry import ToolRegistrar
    from bawan.sources.bsr.client import BsrClient

__all__: list[str] = []


def register_tools(registrar: ToolRegistrar, client: BsrClient | None = None) -> None:
    """T6 will implement the two brokerflow tools; keep the symbol importable meanwhile."""
