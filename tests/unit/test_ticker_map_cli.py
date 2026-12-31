"""bawan.sources.ticker_map 公開 API＋CLI 測試（T6）。

Specs: bawan.sources.ticker-map.public-api
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（:149-153、:33）
- sync_ticker_map(force=False) 自套件 __init__ 匯出；force=True 無視 7 天週期與
  30 分鐘冷卻強制同步，例外往上拋；force=False 尊重守衛（fresh/冷卻/失敗→零值
  SyncResult、不拋）。
- CLI python -m bawan.sources.ticker_map {sync|status|search|insert|delete|replace}
  （無 seed 子命令——初始建表由 sync 完成）。
- 對照表維護不暴露為 MCP tool（結構性事實：本套件無 tools.py；design:33）。
"""

from __future__ import annotations

from datetime import datetime

import pytest

import bawan.sources.ticker_map.store as store_mod
import bawan.sources.ticker_map.sync as sync_mod
from bawan.sources.ticker_map import (
    SyncResult,
    TickerEntry,
    TickerMapStore,
    sync_ticker_map,
)
from bawan.sources.ticker_map.__main__ import main
from bawan.sources.ticker_map.sync import IsinFetchError

_NOW = datetime.now(store_mod._TPE).isoformat(timespec="seconds")


def _entry(code: str = "2330", name: str = "台積電", market: str = "上市",
           delisted: bool = False) -> TickerEntry:
    return TickerEntry(
        company_name=name,
        twse_code=code,
        yf_symbol=sync_mod._yf_symbol(market, code),
        market=market,
        origin="isin_sync",
        delisted=delisted,
    )


def _recording_sync(result: SyncResult | None = None):
    """記錄被呼叫次數的假 sync_official（預設回傳有變化的摘要）。"""
    calls: list[TickerMapStore] = []

    def _fn(store: TickerMapStore) -> SyncResult:
        calls.append(store)
        return result or SyncResult(added=1, updated=2, delisted=3, duration=0.25)

    _fn.calls = calls
    return _fn


def _raising_sync(exc: Exception):
    def _fn(store: TickerMapStore):
        raise exc

    return _fn


@pytest.fixture
def patched_data_path(tmp_path, monkeypatch):
    """套件層預設 DATA_PATH 指向 tmp——測試绝不觸及 in-package 真實資料檔。"""
    monkeypatch.setattr(store_mod, "DATA_PATH", tmp_path / "ticker_map.json")


@pytest.fixture
def store(patched_data_path):
    return TickerMapStore()


@pytest.fixture(autouse=True)
def _offline(monkeypatch):
    """查詢路徑會觸發 ensure_fresh 的預設同步——換成 no-op 假体，绝不真實連網。"""
    fake = _recording_sync(SyncResult(0, 0, 0, 0.0))
    monkeypatch.setattr(sync_mod, "sync_official", fake)
    return fake


class TestSyncTickerMap:
    def test_force_true_bypasses_guards_and_returns_result(self, store, monkeypatch):
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        result = sync_ticker_map(force=True)
        assert (result.added, result.updated, result.delisted) == (1, 2, 3)
        assert result.duration == 0.25
        assert len(fake.calls) == 1

    def test_force_true_propagates_fetch_failure(self, store, monkeypatch):
        monkeypatch.setattr(
            sync_mod, "sync_official", _raising_sync(IsinFetchError("boom"))
        )
        with pytest.raises(IsinFetchError):
            sync_ticker_map(force=True)

    def test_force_false_fresh_skips_sync(self, store, monkeypatch):
        store._write_meta({"last_sync": _NOW})
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        result = sync_ticker_map()
        assert (result.added, result.updated, result.delisted, result.duration) == (0, 0, 0, 0.0)
        assert fake.calls == []

    def test_force_false_stale_syncs_and_records_last_sync(self, store, monkeypatch):
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        result = sync_ticker_map()
        assert result.added == 1
        assert len(fake.calls) == 1
        assert store._read_meta().get("last_sync")

    def test_force_false_failure_returns_zero_and_records_attempt(self, store, monkeypatch):
        monkeypatch.setattr(
            sync_mod, "sync_official", _raising_sync(IsinFetchError("boom"))
        )
        result = sync_ticker_map()
        assert (result.added, result.updated, result.delisted) == (0, 0, 0)
        assert store._read_meta().get("last_sync_attempt")

    def test_force_false_cooldown_skips_sync(self, store, monkeypatch):
        store._write_meta({"last_sync_attempt": _NOW})
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        result = sync_ticker_map()
        assert (result.added, result.updated, result.delisted) == (0, 0, 0)
        assert fake.calls == []


class TestCLI:
    def test_status_empty_store(self, store, capsys):
        assert main(["status"], store=store) == 0
        out = capsys.readouterr().out
        assert "尚未同步" in out
        assert "total=0" in out

    def test_status_reports_counts(self, store, capsys):
        store.insert(_entry())
        store.insert(_entry("6488", "世界晶圓", "上櫃", delisted=True))
        store._write_meta({"last_sync": "2026-12-31T19:00:00+08:00"})
        assert main(["status"], store=store) == 0
        out = capsys.readouterr().out
        assert "2026-12-31T19:00:00+08:00" in out
        assert "total=2" in out
        assert "delisted=1" in out

    def test_search_prints_matches(self, store, capsys):
        store.insert(_entry())
        assert main(["search", "台積"], store=store) == 0
        out = capsys.readouterr().out
        assert "2330" in out
        assert "2330.TW" in out

    def test_search_no_match(self, store, capsys):
        assert main(["search", "查無此名"], store=store) == 0
        assert "無符合" in capsys.readouterr().out

    def test_insert_then_duplicate_fails(self, store, capsys):
        assert main(["insert", "--code", "2331", "--name", "世界"], store=store) == 0
        inserted = store.lookup_by_twse("2331")
        assert inserted is not None
        assert inserted.yf_symbol == "2331.TW"  # 上市慣例推導
        assert main(["insert", "--code", "2331", "--name", "世界"], store=store) == 1
        assert "2331" in capsys.readouterr().err

    def test_delete_existing_then_missing(self, store):
        store.insert(_entry())
        assert main(["delete", "--code", "2330"], store=store) == 0
        assert main(["delete", "--code", "2330"], store=store) == 1

    def test_replace_upserts(self, store):
        store.insert(_entry())
        assert main(["replace", "--code", "2330", "--name", "台積電股份"], store=store) == 0
        assert store.lookup_by_twse("2330").company_name == "台積電股份"
        assert main(
            ["replace", "--code", "6488", "--name", "世界晶圓", "--market", "上櫃"],
            store=store,
        ) == 0
        assert store.lookup_by_twse("6488").yf_symbol == "6488.TWO"

    def test_sync_force_runs_and_reports(self, store, monkeypatch, capsys):
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        assert main(["sync", "--force"], store=store) == 0
        out = capsys.readouterr().out
        assert "added=1" in out
        assert len(fake.calls) == 1

    def test_sync_force_failure_exit_1(self, store, monkeypatch, capsys):
        monkeypatch.setattr(
            sync_mod, "sync_official", _raising_sync(IsinFetchError("boom"))
        )
        assert main(["sync", "--force"], store=store) == 1
        assert "boom" in capsys.readouterr().err

    def test_sync_fresh_skips(self, store, monkeypatch, capsys):
        store._write_meta({"last_sync": _NOW})
        fake = _recording_sync()
        monkeypatch.setattr(sync_mod, "sync_official", fake)
        assert main(["sync"], store=store) == 0
        out = capsys.readouterr().out
        assert "跳過" in out
        assert fake.calls == []

    def test_no_seed_subcommand(self, store):
        with pytest.raises(SystemExit):
            main(["seed"], store=store)
