"""Tool-layer tests for the two brokerflow MCP tools (T6) — offline, fixture-based.

Specs: bawan.brokerflow.tools.ranking-contract / .summary-contract / .no-data-semantics
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §6.3

Tools are thin delegations onto BrokerFlowService (already T5-tested); these
tests cover the tool-layer contract: bare get_broker_* names + read-only
annotations, not-configured ToolError, error mapping (InvalidArgument keeps its
user-facing message without the generic 查詢失敗 prefix; UpstreamUnavailable gets
wrapped), success/no_data shape passthrough, and the honest coverage note.
Helpers reused from the service-layer test module (same precedent as
tests/market_data/test_price_history_tools.py importing its sibling module).
"""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

import pytest
from fastmcp.exceptions import ToolError
from sqlalchemy import create_engine

from bawan.brokerflow import tools
from bawan.brokerflow.store import BROKER_FLOW_METADATA
from bawan.brokerflow.tools import (
    get_broker_branch_ranking,
    get_broker_branch_summary,
    register_tools,
)
from bawan.platform.db import ensure_schema
from bawan.platform.errors import UpstreamUnavailable
from tests.unit.test_brokerflow_service import (
    NOW_AFTER_CUTOFF,
    NOW_BEFORE_CUTOFF,
    FakeClient,
    _row,
    _seed,
    _service,
)


@pytest.fixture()
def engine():
    eng = create_engine("sqlite://")
    ensure_schema(eng, BROKER_FLOW_METADATA)
    yield eng
    eng.dispose()


@pytest.fixture(autouse=True)
def _reset_module_service():
    """Isolate the module-level service between tests (market_data conftest pattern)."""
    previous = tools._service
    tools._service = None
    yield
    tools._service = previous


def _configure_ranking_fixture(engine, *, now=NOW_AFTER_CUTOFF, client: FakeClient | None = None):
    tools.configure(_service(engine, client, now=now))


# --- registration ------------------------------------------------------------------


def test_register_tools_bare_names_and_read_only_annotations() -> None:
    class FakeRegistrar:
        def __init__(self) -> None:
            self.registered: list[tuple[str | None, dict[str, Any] | None, Any]] = []

        def tool(self, **kwargs):
            def decorate(fn):
                self.registered.append((kwargs.get("name"), kwargs.get("annotations"), fn))
                return fn

            return decorate

    registrar = FakeRegistrar()
    # client positional accepted per bawan convention (register_tools(registrar, client));
    # brokerflow ignores it — the BSR client lives inside the configured service.
    register_tools(registrar, FakeClient())

    assert [name for name, _, _ in registrar.registered] == [
        "get_broker_branch_ranking",
        "get_broker_branch_summary",
    ]
    assert all(
        annotations == {"read_only_hint": True} for _, annotations, _ in registrar.registered
    )
    assert [fn for _, _, fn in registrar.registered] == [
        get_broker_branch_ranking,
        get_broker_branch_summary,
    ]


# --- not-configured ----------------------------------------------------------------


def test_ranking_without_configure_raises_tool_error() -> None:
    with pytest.raises(ToolError) as exc_info:
        get_broker_branch_ranking("2330")
    assert "configure(service) was not called" in str(exc_info.value)


def test_summary_without_configure_raises_tool_error() -> None:
    with pytest.raises(ToolError) as exc_info:
        get_broker_branch_summary("2330")
    assert "configure(service) was not called" in str(exc_info.value)


# --- ranking: success shapes --------------------------------------------------------


def test_ranking_success_shape_passthrough(engine) -> None:
    _seed(
        engine,
        date(2026, 12, 30),
        [
            _row(date(2026, 12, 30), "1020", "京Z分公司", "2130.00", 130, 10),
            _row(date(2026, 12, 30), "1020", "京Z分公司", "2135.00", 2171, 2180),
            _row(date(2026, 12, 30), "9B2Z", "台新安南", "2140.00", 1234, 0),
        ],
    )
    _configure_ranking_fixture(engine)

    result = get_broker_branch_ranking("2330", trade_date="2026-12-30")

    assert result["status"] == "success"
    assert result["stock_id"] == "2330"
    assert result["trade_date"] == "2026-12-30"
    assert result["sort_by"] == "buy_shares"
    assert result["coverage"]["fetched_at"] is not None
    assert result["coverage"]["note"] is None
    top = result["rows"][0]
    assert top["rank"] == 1
    assert top["branch_code"] == "1020"
    assert top["buy_shares"] == 2301  # 130 + 2171 across price levels
    assert top["sell_shares"] == 2190  # 10 + 2180
    assert top["net_shares"] == 111
    assert top["buy_amount"] == Decimal("4911985.00")
    assert top["sell_amount"] == Decimal("4675600.00")


def test_ranking_default_day_fetches_via_client(engine) -> None:
    client = FakeClient()
    _configure_ranking_fixture(engine, client=client)

    result = get_broker_branch_ranking("2330")

    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-31"  # attribution = today (trading, after cutoff)
    assert client.calls == ["2330"]
    assert result["rows"]


def test_ranking_no_data_shape(engine) -> None:
    _configure_ranking_fixture(engine, client=FakeClient(csv=None))

    result = get_broker_branch_ranking("2330")

    assert result["status"] == "no_data"
    assert result["stock_id"] == "2330"
    assert result["trade_date"] == "2026-12-31"
    assert "上櫃尚未支援" in result["message"]
    assert "rows" not in result


# --- ranking: error mapping ----------------------------------------------------------


def test_ranking_invalid_stock_id_maps_to_user_facing_message(engine) -> None:
    _configure_ranking_fixture(engine)
    with pytest.raises(ToolError) as exc_info:
        get_broker_branch_ranking("12345")
    message = str(exc_info.value)
    assert "stock_id" in message
    assert "查詢失敗" not in message  # InvalidArgument keeps its message, no generic prefix


def test_ranking_explicit_uncovered_day_raises_no_silent_fallback(engine) -> None:
    _seed(
        engine,
        date(2026, 12, 30),
        [_row(date(2026, 12, 30), "1020", "京Z分公司", "2000.00", 100, 50)],
    )
    _configure_ranking_fixture(engine)
    with pytest.raises(ToolError) as exc_info:
        get_broker_branch_ranking("2330", trade_date="2026-12-29")  # trading day, past, uncovered
    message = str(exc_info.value)
    assert "未覆蓋" in message
    assert "查詢失敗" not in message


def test_ranking_explicit_today_before_cutoff_serves_attribution_day_with_note(engine) -> None:
    _seed(
        engine,
        date(2026, 12, 30),
        [_row(date(2026, 12, 30), "1020", "京Z分公司", "2000.00", 100, 50)],
    )
    _configure_ranking_fixture(engine, now=NOW_BEFORE_CUTOFF)

    result = get_broker_branch_ranking("2330", trade_date="2026-12-31")

    assert result["status"] == "success"
    assert result["trade_date"] == "2026-12-30"  # attribution = previous trading day
    assert result["coverage"]["note"] == "指定日尚未發布"


# --- summary ---------------------------------------------------------------------------


def _seed_summary_day(engine) -> None:
    _seed(
        engine,
        date(2026, 12, 30),
        [_row(date(2026, 12, 30), "1020", "京Z分公司", "2000.00", 100, 50)],
    )


def test_summary_success_shape_and_honest_coverage_note(engine) -> None:
    _seed_summary_day(engine)
    _configure_ranking_fixture(engine)

    result = get_broker_branch_summary("2330")

    assert result["status"] == "success"
    assert result["window"]["requested_days"] == 5
    assert result["window"]["dates_present"] == ["2026-12-30", "2026-12-31"]
    assert result["window"]["first_date"] == "2026-12-30"
    assert result["window"]["last_date"] == "2026-12-31"
    assert "覆蓋 2 個交易日" in result["coverage_note"]
    assert "BSR 無歷史查詢" in result["coverage_note"]
    by_code = {row["branch_code"]: row for row in result["rows"]}
    assert by_code["1020"]["active_days"] == 2
    assert by_code["9B2Z"]["active_days"] == 1


def test_summary_forwards_top_n_to_service(engine) -> None:
    # #2: tool signature exposes top_n (default 30) and forwards it to the service.
    from inspect import signature

    assert signature(get_broker_branch_summary).parameters["top_n"].default == 30
    _seed_summary_day(engine)
    _configure_ranking_fixture(engine)

    result = get_broker_branch_summary("2330", days=5, top_n=1)

    assert len(result["rows"]) == 1  # 2 branches in store; top_n=1 truncates


def test_summary_degrades_when_ensure_fails_but_store_has_data(engine) -> None:
    _seed_summary_day(engine)
    _configure_ranking_fixture(
        engine, client=FakeClient(error=UpstreamUnavailable("BSR 網站無法連線"))
    )

    result = get_broker_branch_summary("2330")

    assert result["status"] == "success"
    assert "今日資料更新失敗" in result["coverage_note"]
    assert result["window"]["dates_present"] == ["2026-12-30"]


def test_summary_empty_store_upstream_failure_raises(engine) -> None:
    _configure_ranking_fixture(
        engine, client=FakeClient(error=UpstreamUnavailable("BSR 網站無法連線"))
    )
    with pytest.raises(ToolError) as exc_info:
        get_broker_branch_summary("2330")
    assert "查詢失敗" in str(exc_info.value)


def test_summary_no_data_cold_start(engine) -> None:
    _configure_ranking_fixture(engine, client=FakeClient(csv=None))

    result = get_broker_branch_summary("2330")

    assert result["status"] == "no_data"
    assert result["rows"] == []
    assert "BSR 無歷史查詢" in result["coverage_note"]
