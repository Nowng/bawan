"""ticker_map：公開 API（public-api spec）。

暴露 sync_ticker_map（外部同步入口）＋store/sync 型別；CLI 見 __main__。
resolve_yf_symbol 屬 router（T8 接線），不在本套件公開面。
"""

from __future__ import annotations

from bawan.sources.ticker_map.store import (
    DuplicateTwseCodeError,
    InvalidEntryError,
    TickerEntry,
    TickerMapError,
    TickerMapStore,
)
from bawan.sources.ticker_map.sync import (
    IsinFetchError,
    IsinParseError,
    SyncResult,
)


def sync_ticker_map(force: bool = False) -> SyncResult:
    """外部同步入口（維護排程／管理腳本用；查詢觸發路徑走 store.ensure_fresh）。

    force=True：無視 7 天週期與 30 分鐘冷卻，強制同步一次；例外往上拋
    （呼叫端決定如何呈現）。
    force=False：尊重 freshness 守衛——新鲜／冷卻／進行中／失敗一律回傳
    零值 SyncResult、绝不抛例外（維護入口也不阻擋呼叫端）。
    """
    from bawan.sources.ticker_map import sync as sync_mod

    store = TickerMapStore()
    if force:
        return sync_mod.sync_official(store)

    captured: list[SyncResult] = []

    def _capture(s: TickerMapStore) -> None:
        captured.append(sync_mod.sync_official(s))

    store.ensure_fresh(sync_fn=_capture)
    if captured:
        return captured[0]
    return SyncResult(added=0, updated=0, delisted=0, duration=0.0)


__all__ = [
    "DuplicateTwseCodeError",
    "InvalidEntryError",
    "IsinFetchError",
    "IsinParseError",
    "SyncResult",
    "TickerEntry",
    "TickerMapError",
    "TickerMapStore",
    "sync_ticker_map",
]
