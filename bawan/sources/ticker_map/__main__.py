"""ticker_map CLI：python -m bawan.sources.ticker_map {sync|status|search|insert|replace|delete}。

Specs: bawan.sources.ticker-map.public-api
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md（:149-153）
- 無 seed 子命令——初始建表由 sync 完成（ISIN 官方表為準）。
- 對照表維護不暴露為 MCP tool（結構性事實：本套件無 tools.py）。
"""

from __future__ import annotations

import argparse
import sys

from bawan.sources.ticker_map import sync as sync_mod
from bawan.sources.ticker_map.store import (
    TickerEntry,
    TickerMapError,
    TickerMapStore,
    _now_ts,
)

_MARKETS = ("上市", "上櫃", "興櫃")


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m bawan.sources.ticker_map",
        description="ISIN 對照表維護（sync／status／search／insert／replace／delete）",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_sync = sub.add_parser("sync", help="同步 ISIN 官方表（預設尊重 freshness 守衛）")
    p_sync.add_argument(
        "--force", action="store_true", help="無視 7 天週期與 30 分鐘冷卻，強制同步"
    )

    sub.add_parser("status", help="顯示同步狀態與条目統計")

    p_search = sub.add_parser("search", help="模糊查詢（名稱／代號／yfinance 符號）")
    p_search.add_argument("query")

    for name, help_text in (
        ("insert", "新增一筆手動条目"),
        ("replace", "upsert 一筆手動条目"),
    ):
        p = sub.add_parser(name, help=help_text)
        p.add_argument("--code", required=True, help="TWSE 代號")
        p.add_argument("--name", required=True, help="公司名稱")
        p.add_argument("--market", default="上市", choices=_MARKETS)
        p.add_argument(
            "--yf-symbol",
            default=None,
            help="明示 yfinance 符號（預設依市場慣例推導 .TW／.TWO）",
        )

    p_delete = sub.add_parser("delete", help="刪除一笔条目")
    p_delete.add_argument("--code", required=True)
    return parser


def _fmt_result(result: sync_mod.SyncResult) -> str:
    return (
        f"同步完成：added={result.added} updated={result.updated} "
        f"delisted={result.delisted} duration={result.duration:.2f}s"
    )


def _cmd_sync(store: TickerMapStore, force: bool) -> int:
    if force:
        print(_fmt_result(sync_mod.sync_official(store)))
        return 0
    captured: list[sync_mod.SyncResult] = []

    def _capture(s: TickerMapStore) -> None:
        captured.append(sync_mod.sync_official(s))

    store.ensure_fresh(sync_fn=_capture)
    if captured:
        print(_fmt_result(captured[0]))
    else:
        print("跳過同步（資料新鲜、冷卻中、已有同步進行中或上次失敗）；--force 可強制同步")
    return 0


def _cmd_status(store: TickerMapStore) -> int:
    meta = store._read_meta()
    entries = store.entries()
    print(f"last_sync={meta.get('last_sync') or '尚未同步'}")
    if meta.get("last_sync_attempt"):
        print(f"last_sync_attempt={meta['last_sync_attempt']}")
    print(f"total={len(entries)}")
    print(f"delisted={sum(1 for e in entries if e.delisted)}")
    print(f"manual={sum(1 for e in entries if e.origin == 'manual')}")
    print(f"isin_sync={sum(1 for e in entries if e.origin == 'isin_sync')}")
    for market in _MARKETS:
        count = sum(1 for e in entries if e.market == market)
        if count:
            print(f"{market}={count}")
    return 0


def _cmd_search(store: TickerMapStore, query: str) -> int:
    matches = store.search(query)
    if not matches:
        print(f"無符合：{query}")
        return 0
    for e in matches:
        flag = "（下市）" if e.delisted else ""
        print(f"{e.twse_code}\t{e.yf_symbol}\t{e.company_name}\t{e.market}{flag}")
    return 0


def _cmd_upsert(store: TickerMapStore, args: argparse.Namespace, *, upsert: bool) -> int:
    yf_symbol = args.yf_symbol or sync_mod._yf_symbol(args.market, args.code)
    entry = TickerEntry(
        company_name=args.name,
        twse_code=args.code,
        yf_symbol=yf_symbol,
        market=args.market,
        origin="manual",
        updated_at=_now_ts(),
    )
    if upsert:
        store.replace(entry)
    else:
        store.insert(entry)
    verb = "更新" if upsert else "新增"
    print(f"{verb}：{entry.twse_code} {entry.company_name}（{entry.yf_symbol}）")
    return 0


def _cmd_delete(store: TickerMapStore, code: str) -> int:
    if store.delete(code):
        print(f"已刪除：{code}")
        return 0
    print(f"查無代號：{code}", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None, *, store: TickerMapStore | None = None) -> int:
    args = _build_parser().parse_args(argv)
    target = store if store is not None else TickerMapStore()
    try:
        if args.command == "sync":
            return _cmd_sync(target, args.force)
        if args.command == "status":
            return _cmd_status(target)
        if args.command == "search":
            return _cmd_search(target, args.query)
        if args.command in ("insert", "replace"):
            return _cmd_upsert(target, args, upsert=args.command == "replace")
        return _cmd_delete(target, args.code)
    except TickerMapError as exc:
        print(f"錯誤：{exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
