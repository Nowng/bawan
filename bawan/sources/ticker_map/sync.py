"""ISIN 官方對照表同步：三 mode 平行抓取＋cp950 regex 解析。

資料來源（2026-12-31 实测）：https://isin.twse.com.tw/isin/C_public.jsp?strMode={2,4,5}
- strMode=2 上市（收錄 股票/ETF/創新板；排除 權證/特別股/ETN/TDR/受益證券）
- strMode=4 上櫃（收錄 股票/ETF；排除 權證/ETN/特別股/受益證券）
- strMode=5 興櫃（無分節標題列，全部收錄）
頁面為 cp950 編碼；分節標題列＝單一 <td>，資料列＝7 個 <td>，
首格為「代號\u3000名稱」（全角空格分隔）。版面改變時抛 IsinParseError，
由呼叫端保留舊表並記錄，永不寫入半套結果。

Specs: bawan.sources.ticker-map.isin-sync
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.1
"""

from __future__ import annotations

import json
import logging
import os
import re
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from datetime import datetime, timedelta, timezone

import requests

from .store import TickerEntry, TickerMapError, TickerMapStore

logger = logging.getLogger(__name__)

ISIN_BASE_URL = "https://isin.twse.com.tw/isin/C_public.jsp"
REQUEST_TIMEOUT = 30
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

DEFAULT_MODES = (2, 4, 5)
_MARKET_BY_MODE = {2: "上市", 4: "上櫃", 5: "興櫃"}
_ALLOWED_SECTIONS = {2: frozenset({"股票", "ETF", "創新板"}), 4: frozenset({"股票", "ETF"})}

_ROW_RE = re.compile(r"<tr[^>]*>.*?</tr>", re.S)
_TD_RE = re.compile(r"<td[^>]*>(.*?)</td>", re.S)
_TAG_RE = re.compile(r"<[^>]+>")


class IsinFetchError(TickerMapError):
    """抓取失敗（網路／HTTP）；呼叫端應保留舊表。"""


class IsinParseError(TickerMapError):
    """頁面版面改變或編碼異常；呼叫端應保留舊表並記錄，永不寫入半套結果。"""


@dataclass(frozen=True)
class SyncResult:
    """merge 結果摘要：added/updated/delisted 筆數＋耗時秒。"""

    added: int
    updated: int
    delisted: int
    duration: float


def _now_ts() -> str:
    """台北時區 ISO8601（秒精度），如 2026-12-31T18:32:00+08:00。"""
    return datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds")


def _write_meta(store: TickerMapStore, last_sync: str) -> None:
    """last_sync 寫入 sidecar sync_meta.json（原子落地；绝不寫進主表）。"""
    meta = store.meta_path
    meta.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=str(meta.parent), suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump({"last_sync": last_sync}, fh, ensure_ascii=False)
            fh.write("\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, meta)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def _clean(cell_html: str) -> str:
    return _TAG_RE.sub("", cell_html).strip()


def _yf_symbol(market: str, code: str) -> str:
    return f"{code}.TW" if market == "上市" else f"{code}.TWO"


def fetch_isin_pages(str_modes: tuple[int, ...] = DEFAULT_MODES) -> dict[int, bytes]:
    """三 mode 平行抓取原始頁面 bytes；任一失敗即抛 IsinFetchError（全有全無）。"""
    for mode in str_modes:
        if mode not in _MARKET_BY_MODE:
            raise ValueError(f"不支援的 strMode: {mode}（僅 {tuple(_MARKET_BY_MODE)}）")
    if not str_modes:
        return {}

    def _get(mode: int) -> bytes:
        url = f"{ISIN_BASE_URL}?strMode={mode}"
        try:
            resp = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT)
            resp.raise_for_status()
        except requests.RequestException as exc:
            raise IsinFetchError(f"strMode={mode} 抓取失敗: {exc}") from exc
        return resp.content

    results: dict[int, bytes] = {}
    errors: list[str] = []
    with ThreadPoolExecutor(max_workers=len(str_modes)) as pool:
        futures = {mode: pool.submit(_get, mode) for mode in str_modes}
        for mode, fut in futures.items():
            try:
                results[mode] = fut.result()
            except IsinFetchError as exc:
                errors.append(str(exc))
    if errors:
        raise IsinFetchError("；".join(errors))
    return {mode: results[mode] for mode in str_modes}


def parse_isin_table(text: str | bytes, str_mode: int) -> list[TickerEntry]:
    """解析單一 strMode 頁面 → 收錄範圍內的 TickerEntry 列表。

    bytes 以 cp950 严格解碼；版面異常（解碼失敗、欄位數不对、首格缺少
    全角空格或代號、解析不到任何資料列）抛 IsinParseError。
    """
    if str_mode not in _MARKET_BY_MODE:
        raise ValueError(f"不支援的 strMode: {str_mode}（僅 {tuple(_MARKET_BY_MODE)}）")
    if isinstance(text, bytes):
        try:
            html = text.decode("cp950")
        except UnicodeDecodeError as exc:
            raise IsinParseError(f"cp950 解碼失敗: {exc}") from exc
    else:
        html = text

    market = _MARKET_BY_MODE[str_mode]
    allowed = _ALLOWED_SECTIONS.get(str_mode)  # None → 興櫃全部收錄
    entries: list[TickerEntry] = []
    section: str | None = None
    warned: set[str] = set()
    for row in _ROW_RE.findall(html):
        cells = _TD_RE.findall(row)
        if not cells:
            continue
        if len(cells) == 1:
            section = _clean(cells[0])
            if allowed is not None and section not in allowed and section not in warned:
                warned.add(section)
                logger.warning("strMode=%d 未收錄分節，跳過: %s", str_mode, section)
            continue
        if len(cells) < 7:
            raise IsinParseError(f"欄位數異常（{len(cells)} 欄，應為 1 或 7）: {_clean(cells[0])!r}")
        first_raw = _TAG_RE.sub("", cells[0])
        first = first_raw.strip()
        if "有價證券" in first:
            continue  # 表頭列
        if "\u3000" not in first_raw:
            raise IsinParseError(f"資料列首格缺少全角空格（版面可能已改變）: {first!r}")
        code, _, name = first_raw.partition("\u3000")
        code = code.strip()
        if not code:
            raise IsinParseError(f"資料列首格缺少代號: {first!r}")
        if allowed is None or section in allowed:
            entries.append(
                TickerEntry(
                    company_name=name.strip(),
                    twse_code=code,
                    yf_symbol=_yf_symbol(market, code),
                    market=market,
                    origin="isin_sync",
                )
            )
    if not entries:
        raise IsinParseError("沒有解析到任何資料列（頁面版面可能已改變）")
    return entries


def merge_isin_entries(store: TickerMapStore, entries: list[TickerEntry]) -> SyncResult:
    """官方解析結果 merge 進本地對照表（spec bawan.sources.ticker-map.isin-merge）。

    語意：
    - 新代號 insert（origin=isin_sync、yf_symbol 依市場慣例）
    - origin=manual 不受同步影響（不更新、不標下市）
    - isin_sync 且官方表已無 → delisted=True（保留項目，歷史價格仍需）
    - 已 delisted 且官方表仍無 → 不重標、不重寫（冪等）
    - delisted 項目重回官方表 → 復活（delisted=False）
    - isin_sync 名稱/市場隨官方表更新（yf_symbol 重推導）；無變化不重寫
    - 異動筆更新 updated_at；成功後 last_sync 寫入 sidecar（即使官方表為空）
    """
    start = time.monotonic()
    now = _now_ts()
    official = {e.twse_code: e for e in entries}
    existing = {e.twse_code: e for e in store.entries()}

    added = updated = delisted = 0
    for code, off in official.items():
        cur = existing.get(code)
        if cur is None:
            store.insert(replace(off, updated_at=now))
            added += 1
        elif cur.origin == "manual":
            continue
        elif cur.delisted or cur.company_name != off.company_name or cur.market != off.market:
            store.replace(replace(off, updated_at=now))
            updated += 1

    for code, cur in existing.items():
        if code in official or cur.origin == "manual" or cur.delisted:
            continue
        store.replace(replace(cur, delisted=True, updated_at=now))
        delisted += 1

    _write_meta(store, now)
    duration = time.monotonic() - start
    logger.info(
        "ISIN sync merge: added=%d updated=%d delisted=%d duration=%.3fs",
        added, updated, delisted, duration,
    )
    return SyncResult(added=added, updated=updated, delisted=delisted, duration=duration)


def sync_official(
    store: TickerMapStore, str_modes: tuple[int, ...] = DEFAULT_MODES
) -> SyncResult:
    """完整同步管線：平行抓取三 mode → 逐 mode 解析 → 一次性 merge 進本地對照表。

    全有全無：任一抓取／解析失敗即抛 IsinFetchError／IsinParseError，
    呼叫端（freshness guard）保留舊表並記錄，绝不寫入半套結果。
    成功時由 merge_isin_entries 把 last_sync 寫入 sidecar（即使官方表為空）。
    """
    pages = fetch_isin_pages(str_modes)
    entries: list[TickerEntry] = []
    for mode in str_modes:
        entries.extend(parse_isin_table(pages[mode], mode))
    return merge_isin_entries(store, entries)
