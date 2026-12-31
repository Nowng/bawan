"""Availability + lazy-wiring tests for ``bawan.brokerflow`` registration (T7).

Specs: bawan.brokerflow.availability-contract（dddocr 缺席→零註冊＋恰好一行 warning
＋永不 raise）、bawan.brokerflow.wiring-layers（存在→lazy wiring 沿
market_data/history 前例：get_platform_settings → create_engine_from_settings →
service → configure，再委派 tools.register_tools）。
Design: docs/superwagui/specs/2026-12-31-broker-branch-flow-design.md §availability

ddddocr 在本 venv 未安裝——缺席路徑為環境常態；存在路徑以 monkeypatch find_spec
模擬。wiring 目標（config/db/BsrClient/BrokerFlowService）全以 stub 攔截，測試
完全離線、不觸 DB、不觸網路。
"""

from __future__ import annotations

import importlib
import importlib.util
import logging
from types import SimpleNamespace
from typing import Any

import pytest

import bawan.brokerflow as brokerflow_pkg
from bawan.brokerflow import tools


class FakeRegistrar:
    def __init__(self) -> None:
        self.registered: list[tuple[str | None, dict[str, Any] | None, Any]] = []

    def tool(self, **kwargs):
        def decorate(fn):
            self.registered.append((kwargs.get("name"), kwargs.get("annotations"), fn))
            return fn

        return decorate


@pytest.fixture(autouse=True)
def _restore_service():
    """Isolate the module-level service between tests (tools-test precedent)."""
    previous = tools._service
    yield
    tools._service = previous


def test_package_import_never_depends_on_extra(monkeypatch) -> None:
    """Import/reload of the package succeeds with dddocr absent (no top-level import)."""
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    mod = importlib.reload(brokerflow_pkg)
    assert callable(mod.register_tools)
    assert callable(mod.brokerflow_extra_available)
    assert mod.brokerflow_extra_available() is False


def test_extra_available_reflects_find_spec(monkeypatch) -> None:
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)
    assert brokerflow_pkg.brokerflow_extra_available() is False
    monkeypatch.setattr(
        importlib.util, "find_spec", lambda name: object() if name == "ddddocr" else None
    )
    assert brokerflow_pkg.brokerflow_extra_available() is True


def test_extra_absent_registers_zero_tools_warns_once_and_never_raises(monkeypatch, caplog) -> None:
    """availability-contract：零註冊＋恰好一行清晰 warning＋永不 raise＋不觸 wiring。"""
    monkeypatch.setattr(importlib.util, "find_spec", lambda name: None)

    def _boom(*args, **kwargs):
        raise AssertionError("must not wire the database when the extra is absent")

    monkeypatch.setattr("bawan.platform.db.create_engine_from_settings", _boom)

    registrar = FakeRegistrar()
    caplog.set_level(logging.WARNING, logger="bawan.brokerflow")
    brokerflow_pkg.register_tools(registrar, client=None)  # must never raise

    assert registrar.registered == []
    warnings = [r for r in caplog.records if r.levelno >= logging.WARNING]
    assert len(warnings) == 1
    message = warnings[0].getMessage()
    assert "brokerflow tools not registered" in message
    assert "brokerflow extra missing" in message
    assert "pip install 'bawan-mcp[brokerflow]'" in message


def test_extra_present_wires_service_then_registers_two_tools(monkeypatch) -> None:
    """wiring-layers：lazy wiring（settings→engine→schema→service→configure）→委派註冊。"""
    real_find_spec = importlib.util.find_spec
    monkeypatch.setattr(
        importlib.util,
        "find_spec",
        lambda name: real_find_spec(name) if name != "ddddocr" else object(),
    )

    engine_sentinel = object()
    settings_sentinel = SimpleNamespace(database="sqlite://")
    calls: list[tuple[Any, ...]] = []

    class FakeBsrClient:
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            calls.append(("bsr_client", args, kwargs))

    class FakeService:
        def __init__(self, engine: Any, client: Any, **kwargs: Any) -> None:
            calls.append(("service", engine, client))

    monkeypatch.setattr("bawan.platform.config.get_platform_settings", lambda: settings_sentinel)

    def fake_create_engine(database: Any):
        calls.append(("engine", database))
        return engine_sentinel

    monkeypatch.setattr("bawan.platform.db.create_engine_from_settings", fake_create_engine)
    monkeypatch.setattr(
        "bawan.platform.db.ensure_schema", lambda engine, metadata: calls.append(("schema", engine))
    )
    monkeypatch.setattr("bawan.sources.bsr.client.BsrClient", FakeBsrClient)
    monkeypatch.setattr("bawan.brokerflow.service.BrokerFlowService", FakeService)

    registrar = FakeRegistrar()
    brokerflow_pkg.register_tools(registrar, client=None)

    # 委派註冊：兩個裸名工具＋read-only annotations（tools.register_tools 實作）
    assert [name for name, _, _ in registrar.registered] == [
        "get_broker_branch_ranking",
        "get_broker_branch_summary",
    ]
    assert all(ann == {"read_only_hint": True} for _, ann, _ in registrar.registered)

    # lazy wiring 順序：settings→engine→schema→bsr client→service→configure
    assert ("engine", "sqlite://") in calls
    assert ("schema", engine_sentinel) in calls
    assert any(kind == "bsr_client" for kind, *_ in calls)
    service_clients = [c for c in calls if c[0] == "service"]
    assert len(service_clients) == 1
    assert service_clients[0][1] is engine_sentinel
    assert isinstance(service_clients[0][2], FakeBsrClient)
    assert isinstance(tools._service, FakeService)
