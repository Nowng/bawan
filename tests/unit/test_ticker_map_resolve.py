"""Tests for bawan.sources.ticker_map resolve_yf_symbol (T5).

Spec: bawan.sources.ticker-map.symbol-resolution
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.1.2
- 表內命中 → 回傳 stored yf_symbol（delisted 項目仍回傳——可用性由呼叫端決定）。
- 表內未命中 → 回傳候選清單 [.TW, .TWO]（依序），供路由器探測（§5）。
"""

from __future__ import annotations

import pytest

from bawan.sources.ticker_map import TickerEntry, TickerMapStore


def entry(code: str, name: str = "測試", yf: str | None = None,
          market: str = "上市", origin: str = "manual", delisted: bool = False) -> TickerEntry:
    return TickerEntry(
        company_name=name, twse_code=code,
        yf_symbol=yf if yf is not None else f"{code}.TW" if market == "上市" else f"{code}.TWO",
        market=market, origin=origin, delisted=delisted, updated_at="2026-12-31",
    )


@pytest.fixture
def store(tmp_path) -> TickerMapStore:
    return TickerMapStore(data_path=tmp_path / "ticker_map.json")


class TestResolveHit:
    def test_hit_returns_stored_symbol(self, store):
        store.insert(entry("2330", "台積電"))
        assert store.resolve_yf_symbol("2330") == "2330.TW"

    def test_hit_otc_market_returns_two_suffix(self, store):
        store.insert(entry("6488", "世界晶圓", market="上櫃"))
        assert store.resolve_yf_symbol("6488") == "6488.TWO"

    def test_delisted_entry_still_returns_stored_symbol(self, store):
        # delisted≠unavailable：歷史價格仍需，可用性由呼叫端（router）決定
        store.insert(entry("2330", "台積電", delisted=True))
        assert store.resolve_yf_symbol("2330") == "2330.TW"

    def test_manual_custom_symbol_wins_over_convention(self, store):
        store.insert(entry("2330", "台積電", yf="TSM"))
        assert store.resolve_yf_symbol("2330") == "TSM"


class TestResolveMiss:
    def test_miss_returns_candidates_in_order(self, store):
        store.insert(entry("2330"))
        assert store.resolve_yf_symbol("9999") == ["9999.TW", "9999.TWO"]

    def test_miss_on_empty_table(self, store):
        assert store.resolve_yf_symbol("1101") == ["1101.TW", "1101.TWO"]

    def test_miss_is_not_confused_by_substring(self, store):
        # 表內有 23300（假想）—not 2330：精確代號比對，不做子字串命中
        store.insert(entry("23300", "測試"))
        assert store.resolve_yf_symbol("2330") == ["2330.TW", "2330.TWO"]
