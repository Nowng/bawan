"""Tests for bawan.sources.ticker_map freshness guard (T4).

Spec: bawan.sources.ticker-map.freshness-guard
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.1.2
- 查詢入口（lookup_by_twse/search）先過 ensure_fresh()：last_sync 空或 >7 天 → 觸發同步。
- 同步失敗 → 服務舊資料＋log warning、绝不阻擋查詢；30 分鐘冷卻（last_sync_attempt）。
- single-flight lock：僅一個同步在跑。
"""

from __future__ import annotations

import json
import tempfile
import threading
from datetime import datetime, timedelta, timezone

import pytest

from bawan.sources.ticker_map import TickerEntry, TickerMapStore

TPE = timezone(timedelta(hours=8))


def entry(code: str = "2330", name: str = "台積電", yf: str = "2330.TW",
          market: str = "上市", origin: str = "manual") -> TickerEntry:
    return TickerEntry(
        company_name=name, twse_code=code, yf_symbol=yf,
        market=market, origin=origin, delisted=False, updated_at="2026-12-31",
    )


def ts(**delta) -> str:
    """ISO8601（台北時區）時間戳，自現在偏移 delta（秒精度）。"""
    return (datetime.now(TPE) - timedelta(**delta)).isoformat(timespec="seconds")


def write_meta(store: TickerMapStore, **fields) -> None:
    store.meta_path.parent.mkdir(parents=True, exist_ok=True)
    store.meta_path.write_text(json.dumps(fields, ensure_ascii=False), encoding="utf-8")


def read_meta(store: TickerMapStore) -> dict:
    if not store.meta_path.exists():
        return {}
    return json.loads(store.meta_path.read_text(encoding="utf-8"))


class FakeSync:
    """可注入的同步函數：記錄呼叫次數；可模擬失敗。"""

    def __init__(self, fail: bool = False) -> None:
        self.calls = 0
        self.fail = fail

    def __call__(self, store: TickerMapStore) -> None:
        self.calls += 1
        if self.fail:
            raise RuntimeError("synthetic sync failure")


@pytest.fixture
def store(tmp_path) -> TickerMapStore:
    return TickerMapStore(data_path=tmp_path / "ticker_map.json")


class TestEnsureFreshCycle:
    def test_fresh_sidecar_skips_sync(self, store):
        write_meta(store, last_sync=ts(days=1))
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is True
        assert fake.calls == 0

    def test_stale_sidecar_triggers_sync(self, store):
        write_meta(store, last_sync=ts(days=8))
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is True
        assert fake.calls == 1
        meta = read_meta(store)
        assert "last_sync" in meta
        last = datetime.fromisoformat(meta["last_sync"])
        assert datetime.now(TPE) - last < timedelta(minutes=1)

    def test_missing_sidecar_triggers_sync(self, store):
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is True
        assert fake.calls == 1

    def test_exactly_seven_days_is_still_fresh(self, store):
        # 週期＝7 天：未超過 7 天不觸發（邊界：>7 天才 stale）
        write_meta(store, last_sync=ts(days=6, hours=23))
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is True
        assert fake.calls == 0


class TestEnsureFreshCooldown:
    def test_recent_failure_cools_down(self, store):
        write_meta(store, last_sync=ts(days=8), last_sync_attempt=ts(minutes=5))
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is False
        assert fake.calls == 0  # 30 分鐘內不重試

    def test_cooldown_expired_retries(self, store):
        write_meta(store, last_sync=ts(days=8), last_sync_attempt=ts(minutes=31))
        fake = FakeSync()
        assert store.ensure_fresh(sync_fn=fake) is True
        assert fake.calls == 1

    def test_failure_records_attempt_and_serves_stale(self, store, caplog):
        store.insert(entry())
        old_last_sync = ts(days=8)
        write_meta(store, last_sync=old_last_sync)
        fake = FakeSync(fail=True)
        with caplog.at_level("WARNING"):
            result = store.ensure_fresh(sync_fn=fake)
        assert result is False
        assert fake.calls == 1
        meta = read_meta(store)
        assert "last_sync_attempt" in meta  # 失敗記錄嘗試時間供冷卻
        assert meta["last_sync"] == old_last_sync  # 失敗不更新成功時間（保留舊值）
        assert any("同步" in r.message or "sync" in r.message.lower() for r in caplog.records)


class TestEnsureFreshSingleFlight:
    def test_lock_held_skips_sync(self, store):
        write_meta(store, last_sync=ts(days=8))
        fake = FakeSync()
        acquired = store._sync_lock.acquire(blocking=False)
        assert acquired, "test should hold the single-flight lock"
        try:
            assert store.ensure_fresh(sync_fn=fake) is False
            assert fake.calls == 0  # 僅一個同步在跑；鎖被持有→跳過
        finally:
            store._sync_lock.release()

    def test_concurrent_queries_only_one_sync(self, store):
        write_meta(store, last_sync=ts(days=8))
        started = threading.Event()
        release = threading.Event()
        calls = []

        def slow_sync(s):
            calls.append(s)
            started.set()
            release.wait(timeout=5)

        store.insert(entry())
        t = threading.Thread(target=lambda: store.ensure_fresh(sync_fn=slow_sync))
        t.start()
        assert started.wait(timeout=5)
        # 第二個查詢在第一個同步進行中→single-flight 跳過（不Blocking等待）
        assert store.ensure_fresh(sync_fn=slow_sync) is False
        release.set()
        t.join(timeout=5)
        assert len(calls) == 1  # 僅一個同步實際執行


class TestQueryEntryGuards:
    def test_lookup_triggers_ensure_fresh(self, store):
        store.insert(entry())
        write_meta(store, last_sync=ts(days=8))
        fake = FakeSync()
        found = store.lookup_by_twse("2330", sync_fn=fake)
        assert fake.calls == 1
        assert found is not None
        assert found.company_name == "台積電"

    def test_search_triggers_ensure_fresh(self, store):
        store.insert(entry())
        write_meta(store, last_sync=ts(days=8))
        fake = FakeSync()
        hits = store.search("積電", sync_fn=fake)
        assert fake.calls == 1
        assert {e.twse_code for e in hits} == {"2330"}

    def test_fresh_lookup_does_not_sync(self, store):
        store.insert(entry())
        write_meta(store, last_sync=ts(days=1))
        fake = FakeSync()
        found = store.lookup_by_twse("2330", sync_fn=fake)
        assert fake.calls == 0
        assert found is not None

    def test_sync_failure_does_not_block_query(self, store):
        # 同步失敗→服務舊資料、查詢永不被阻斷
        store.insert(entry())
        write_meta(store, last_sync=ts(days=8))
        fake = FakeSync(fail=True)
        found = store.lookup_by_twse("2330", sync_fn=fake)
        assert found is not None  # 舊資料仍服務
        assert found.twse_code == "2330"

    def test_default_sync_fn_is_lazy_real_sync(self, store, monkeypatch):
        # sync_fn 未注入→lazy import 真實同步管線（此處以 monkeypatch 驗證委派）
        called = {}

        def fake_official(s, *a, **k):
            called["s"] = s
            return None

        import bawan.sources.ticker_map.sync as sync_mod
        monkeypatch.setattr(sync_mod, "sync_official", fake_official, raising=False)
        write_meta(store, last_sync=ts(days=8))
        # 不傳 sync_fn→ensure_fresh 應使用預設（lazy）管線
        store.ensure_fresh()
        assert called.get("s") is store


class TestWriteMetaOSErrorSwallowed:
    """Review m2：sidecar 寫入 OSError 绝不阻擋查詢（ensure_fresh「never raise」語意）。

    mkdir/mkstemp 原在 try 外→唯讀挂载目錄/磁碟滿時 OSError 直接 propagates，
    把「同步失敗服務舊資料」升級成查詢錯誤。修复：整段寫入序列入 try、
    OSError→log warning＋吞掉；非 OSError（程式錯誤）仍 cleanup＋propagate。
    """

    @staticmethod
    def _boom(*a, **k):
        raise PermissionError(13, "read-only file system")

    def test_write_meta_swallows_mkstemp_oserror(self, store, monkeypatch):
        monkeypatch.setattr(tempfile, "mkstemp", self._boom)
        store._write_meta({"last_sync_attempt": "x"})  # 不得 raise

    def test_ensure_fresh_returns_false_when_sidecar_write_fails(self, store, monkeypatch, caplog):
        monkeypatch.setattr(tempfile, "mkstemp", self._boom)
        fake = FakeSync(fail=True)
        with caplog.at_level("WARNING"):
            result = store.ensure_fresh(sync_fn=fake)  # sidecar 失敗不得升級為查詢錯誤
        assert result is False
        assert fake.calls == 1
