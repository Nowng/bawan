"""Tests for bawan.sources.ticker_map store (T1: entry schema + store CRUD).

Specs: bawan.sources.ticker-map.entry-schema, bawan.sources.ticker-map.store-ops
"""

from __future__ import annotations

import json
import os
import threading
from pathlib import Path

import pytest

from bawan.sources.ticker_map import TickerEntry, TickerMapStore
from bawan.sources.ticker_map.store import DuplicateTwseCodeError, InvalidEntryError

PACKAGE_DATA = Path(__file__).resolve().parents[2] / "bawan" / "sources" / "ticker_map" / "data" / "ticker_map.json"


def make_store(tmp_path: Path) -> TickerMapStore:
    return TickerMapStore(data_path=tmp_path / "ticker_map.json")


def entry(code: str = "2330", name: str = "台積電", yf: str = "2330.TW",
          market: str = "上市", origin: str = "manual") -> TickerEntry:
    return TickerEntry(
        company_name=name, twse_code=code, yf_symbol=yf,
        market=market, origin=origin, delisted=False, updated_at="2026-12-31",
    )


class TestPackageDataFile:
    def test_in_package_data_file_exists_with_schema(self):
        assert PACKAGE_DATA.exists(), "in-package ticker_map.json must be versioned"
        doc = json.loads(PACKAGE_DATA.read_text(encoding="utf-8"))
        assert doc["schema_version"] == 1
        assert isinstance(doc["entries"], list)

    def test_entries_have_required_fields(self):
        doc = json.loads(PACKAGE_DATA.read_text(encoding="utf-8"))
        required = {"company_name", "twse_code", "yf_symbol", "market", "origin", "delisted", "updated_at"}
        for e in doc["entries"]:
            assert required <= set(e), f"entry missing fields: {required - set(e)}"


class TestTickerEntrySchema:
    def test_valid_entry_roundtrips(self):
        e = entry()
        assert e.twse_code == "2330"
        assert e.delisted is False

    def test_market_must_be_one_of_three(self):
        for bad in ("NASDAQ", "第四市場", ""):
            with pytest.raises(InvalidEntryError):
                entry(market=bad)

    def test_origin_must_be_manual_or_isin_sync(self):
        with pytest.raises(InvalidEntryError):
            entry(origin="scraped")

    def test_empty_code_rejected(self):
        with pytest.raises(InvalidEntryError):
            entry(code="  ")


class TestStoreCrud:
    def test_insert_then_lookup(self, tmp_path):
        store = make_store(tmp_path)
        store.insert(entry())
        found = store.lookup_by_twse("2330")
        assert found is not None
        assert found.company_name == "台積電"
        assert found.yf_symbol == "2330.TW"

    def test_lookup_unknown_returns_none(self, tmp_path):
        store = make_store(tmp_path)
        assert store.lookup_by_twse("9999") is None

    def test_insert_duplicate_raises(self, tmp_path):
        store = make_store(tmp_path)
        store.insert(entry())
        with pytest.raises(DuplicateTwseCodeError):
            store.insert(entry(name="另一種公司"))

    def test_delete(self, tmp_path):
        store = make_store(tmp_path)
        store.insert(entry())
        assert store.delete("2330") is True
        assert store.delete("2330") is False
        assert store.lookup_by_twse("2330") is None

    def test_replace_upserts(self, tmp_path):
        store = make_store(tmp_path)
        store.insert(entry())
        store.replace(entry(name="台積電（更新）", yf="2330.TW", market="上市"))
        assert store.lookup_by_twse("2330").company_name == "台積電（更新）"
        # replace on unknown code inserts
        store.replace(entry(code="2317", name="台積電", yf="2317.TW"))
        assert store.lookup_by_twse("2317") is not None

    def test_search_hits_all_three_fields(self, tmp_path):
        store = make_store(tmp_path)
        store.insert(entry(code="2330", name="台積電", yf="2330.TW"))
        store.insert(entry(code="2317", name="鴻海", yf="2317.TW", market="上市"))
        store.insert(entry(code="6488", name="globalwafers", yf="6488.TWO", market="上櫃"))
        assert {e.twse_code for e in store.search("積電")} == {"2330"}
        assert {e.twse_code for e in store.search("2317")} == {"2317"}
        assert {e.twse_code for e in store.search("globalwafers")} == {"6488"}
        assert store.search("不存在的字串") == []

    def test_write_is_valid_json_and_persistent(self, tmp_path):
        path = tmp_path / "ticker_map.json"
        store = TickerMapStore(data_path=path)
        store.insert(entry())
        doc = json.loads(path.read_text(encoding="utf-8"))
        assert doc["schema_version"] == 1
        assert doc["entries"][0]["twse_code"] == "2330"
        # second store instance over same path sees the entry
        assert TickerMapStore(data_path=path).lookup_by_twse("2330") is not None


class TestExternalEditAndConcurrency:
    def test_reload_detects_external_change(self, tmp_path):
        path = tmp_path / "ticker_map.json"
        store = TickerMapStore(data_path=path)
        store.insert(entry(code="2330"))
        # external edit: rewrite file with extra entry, bump mtime
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["entries"].append({
            "company_name": "外部編輯", "twse_code": "2454", "yf_symbol": "2454.TW",
            "market": "上市", "origin": "manual", "delisted": False, "updated_at": "2026-12-31",
        })
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        future = os.stat(path).st_mtime + 5
        os.utime(path, (future, future))
        # same store instance must see the externally added entry
        assert store.lookup_by_twse("2454") is not None

    def test_merge_on_write_preserves_external_edits(self, tmp_path):
        path = tmp_path / "ticker_map.json"
        store = TickerMapStore(data_path=path)
        store.insert(entry(code="2330"))
        # external edit adds another entry
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["entries"].append({
            "company_name": "外部編輯", "twse_code": "2454", "yf_symbol": "2454.TW",
            "market": "上市", "origin": "manual", "delisted": False, "updated_at": "2026-12-31",
        })
        path.write_text(json.dumps(doc, ensure_ascii=False), encoding="utf-8")
        future = os.stat(path).st_mtime + 5
        os.utime(path, (future, future))
        # store write must merge, not clobber the external entry
        store.insert(entry(code="3231", name="緯創", yf="3231.TW"))
        final = {e["twse_code"] for e in json.loads(path.read_text(encoding="utf-8"))["entries"]}
        assert final == {"2330", "2454", "3231"}

    def test_concurrent_inserts_all_land(self, tmp_path):
        store = make_store(tmp_path)
        errors: list[Exception] = []

        def worker(i: int):
            try:
                store.insert(entry(code=f"{1000 + i}", name=f"公司{i}", yf=f"{1000 + i}.TW"))
            except Exception as exc:  # pragma: no cover - failure path
                errors.append(exc)

        threads = [threading.Thread(target=worker, args=(i,)) for i in range(12)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        assert errors == []
        codes = {e.twse_code for e in store.entries()}
        assert codes == {f"{1000 + i}" for i in range(12)}
