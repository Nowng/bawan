"""T3：sync merge 策略（spec bawan.sources.ticker-map.isin-merge）。

語意：新代號 insert（origin=isin_sync、yf_symbol 慣例推導）；表內 origin=isin_sync
且官方表已無之項目標記 delisted=true（保留項目）；origin=manual 不受同步影響；
isin_sync 項目名稱/市場隨官方表更新；成功後更新 last_sync（sidecar sync_meta.json）；
回傳 SyncResult{added,updated,delisted,duration}＋log 摘要。
"""

import json
import re
from pathlib import Path

import pytest

from bawan.sources.ticker_map.store import TickerEntry, TickerMapStore
from bawan.sources.ticker_map.sync import SyncResult, merge_isin_entries

TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+08:00$")
FROZEN_TS = "2026-01-01T00:00:00+08:00"


def _entry(code: str, name: str, market: str, *, origin: str = "isin_sync",
           delisted: bool = False, updated_at: str = "", yf: str | None = None) -> TickerEntry:
    yf = yf or (f"{code}.TW" if market == "上市" else f"{code}.TWO")
    return TickerEntry(
        company_name=name, twse_code=code, yf_symbol=yf, market=market,
        origin=origin, delisted=delisted, updated_at=updated_at,
    )


@pytest.fixture()
def store(tmp_path: Path) -> TickerMapStore:
    return TickerMapStore(data_path=tmp_path / "ticker_map.json")


class TestMergeInserts:
    def test_new_codes_inserted(self, store: TickerMapStore) -> None:
        result = merge_isin_entries(store, [
            _entry("1101", "台泥", "上市"),
            _entry("1240", "茂生農經", "上櫃"),
        ])
        assert isinstance(result, SyncResult)
        assert (result.added, result.updated, result.delisted) == (2, 0, 0)
        assert result.duration >= 0
        listed = store.lookup_by_twse("1101")
        assert listed is not None
        assert listed.origin == "isin_sync"
        assert listed.yf_symbol == "1101.TW"
        assert TS_RE.match(listed.updated_at)
        assert store.lookup_by_twse("1240").yf_symbol == "1240.TWO"

    def test_idempotent_second_merge(self, store: TickerMapStore) -> None:
        entries = [_entry("1101", "台泥", "上市"), _entry("1240", "茂生農經", "上櫃")]
        merge_isin_entries(store, entries)
        result = merge_isin_entries(store, entries)
        assert (result.added, result.updated, result.delisted) == (0, 0, 0)


class TestMergeManualUntouched:
    def test_manual_entry_not_modified(self, store: TickerMapStore) -> None:
        store.insert(_entry("2330", "台積電", "上市", origin="manual",
                            yf="2330.CUSTOM", updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [_entry("2330", "台積電", "上市")])
        assert (result.added, result.updated, result.delisted) == (0, 0, 0)
        e = store.lookup_by_twse("2330")
        assert e.origin == "manual"
        assert e.yf_symbol == "2330.CUSTOM"
        assert e.updated_at == FROZEN_TS

    def test_manual_entry_absent_from_official_not_delisted(self, store: TickerMapStore) -> None:
        store.insert(_entry("8888", "手動維護", "上市", origin="manual"))
        result = merge_isin_entries(store, [_entry("1101", "台泥", "上市")])
        assert result.delisted == 0
        assert store.lookup_by_twse("8888").delisted is False


class TestMergeDelisted:
    def test_missing_isin_entry_marked_delisted(self, store: TickerMapStore) -> None:
        store.insert(_entry("9999", "下市公司", "上市", updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [_entry("1101", "台泥", "上市")])
        assert result.delisted == 1
        e = store.lookup_by_twse("9999")
        assert e.delisted is True
        assert e.company_name == "下市公司"  # 保留項目（歷史價格仍需）
        assert TS_RE.match(e.updated_at)

    def test_already_delisted_not_remarked(self, store: TickerMapStore) -> None:
        store.insert(_entry("9998", "已下市", "上市", delisted=True, updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [])
        assert (result.updated, result.delisted) == (0, 0)
        e = store.lookup_by_twse("9998")
        assert e.delisted is True
        assert e.updated_at == FROZEN_TS  # 無變化不重寫

    def test_delisted_entry_revived_when_back_in_official(self, store: TickerMapStore) -> None:
        store.insert(_entry("1102", "亞泥", "上市", delisted=True, updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [_entry("1102", "亞泥", "上市")])
        assert result.updated == 1
        e = store.lookup_by_twse("1102")
        assert e.delisted is False
        assert TS_RE.match(e.updated_at)


class TestMergeUpdates:
    def test_name_updated(self, store: TickerMapStore) -> None:
        store.insert(_entry("1101", "舊名", "上市", updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [_entry("1101", "新名", "上市")])
        assert result.updated == 1
        e = store.lookup_by_twse("1101")
        assert e.company_name == "新名"
        assert e.origin == "isin_sync"
        assert TS_RE.match(e.updated_at)

    def test_market_change_rederives_yf_symbol(self, store: TickerMapStore) -> None:
        store.insert(_entry("1240", "茂生農經", "上市", yf="1240.TW"))
        result = merge_isin_entries(store, [_entry("1240", "茂生農經", "上櫃")])
        assert result.updated == 1
        e = store.lookup_by_twse("1240")
        assert e.market == "上櫃"
        assert e.yf_symbol == "1240.TWO"  # yf_symbol 隨市場慣例重推導

    def test_unchanged_entry_not_touched(self, store: TickerMapStore) -> None:
        store.insert(_entry("1101", "台泥", "上市", updated_at=FROZEN_TS))
        result = merge_isin_entries(store, [_entry("1101", "台泥", "上市")])
        assert (result.added, result.updated, result.delisted) == (0, 0, 0)
        assert store.lookup_by_twse("1101").updated_at == FROZEN_TS


class TestMergeMeta:
    def test_last_sync_written_to_sidecar(self, store: TickerMapStore, tmp_path: Path) -> None:
        merge_isin_entries(store, [_entry("1101", "台泥", "上市")])
        meta = json.loads((tmp_path / "sync_meta.json").read_text(encoding="utf-8"))
        assert TS_RE.match(meta["last_sync"])
        # sidecar  convention：meta 绝不寫進 ticker_map.json 本體
        doc = json.loads((tmp_path / "ticker_map.json").read_text(encoding="utf-8"))
        assert "last_sync" not in doc

    def test_empty_official_still_updates_last_sync(self, store: TickerMapStore, tmp_path: Path) -> None:
        merge_isin_entries(store, [])
        meta = json.loads((tmp_path / "sync_meta.json").read_text(encoding="utf-8"))
        assert TS_RE.match(meta["last_sync"])


class TestMergeLog:
    def test_log_summary(self, store: TickerMapStore, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level("INFO", logger="bawan.sources.ticker_map.sync"):
            merge_isin_entries(store, [_entry("1101", "台泥", "上市")])
        assert "added=1" in caplog.text
