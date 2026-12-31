"""ISIN 公開對照表 store：lazy 載入、mtime 變更偵測、原子寫入（tmp＋os.replace）、
merge-on-write（重讀最新檔再套用變更、不覆蓋外部編輯）、threading.Lock 保護。

Specs: bawan.sources.ticker-map.entry-schema, bawan.sources.ticker-map.store-ops
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.1
"""

from __future__ import annotations

import json
import os
import tempfile
import threading
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "ticker_map.json"

SCHEMA_VERSION = 1
_MARKETS = frozenset({"上市", "上櫃", "興櫃"})
_ORIGINS = frozenset({"manual", "isin_sync"})


class TickerMapError(Exception):
    """ticker_map 模組基底例外。"""


class InvalidEntryError(TickerMapError, ValueError):
    """entry 欄位不合 schema（market/origin 枚举、代號空字串）。"""


class DuplicateTwseCodeError(TickerMapError, ValueError):
    """insert 時 twse_code 已存在。"""


@dataclass(frozen=True)
class TickerEntry:
    """一筆股票代號對照：ISIN 官方表格＋手動維護共用同一 schema。"""

    company_name: str
    twse_code: str
    yf_symbol: str
    market: str  # 上市 | 上櫃 | 興櫃
    origin: str  # manual | isin_sync
    delisted: bool = False
    updated_at: str = ""

    def __post_init__(self) -> None:
        if self.market not in _MARKETS:
            raise InvalidEntryError(f"market 必須為 {'|'.join(sorted(_MARKETS))} 之一，收到 {self.market!r}")
        if self.origin not in _ORIGINS:
            raise InvalidEntryError(f"origin 必須為 manual|isin_sync，收到 {self.origin!r}")
        if not self.twse_code.strip():
            raise InvalidEntryError("twse_code 不可為空")

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, raw: dict) -> TickerEntry:
        try:
            return cls(
                company_name=raw["company_name"],
                twse_code=raw["twse_code"],
                yf_symbol=raw["yf_symbol"],
                market=raw["market"],
                origin=raw["origin"],
                delisted=bool(raw.get("delisted", False)),
                updated_at=raw.get("updated_at", ""),
            )
        except KeyError as exc:
            raise InvalidEntryError(f"entry 缺少欄位 {exc}") from exc


class TickerMapStore:
    """JSON 對照表 store。

    - lazy：首次使用時才讀檔；以 st_mtime_ns 偵測外部變更後重讀。
    - 寫入：先重讀磁碟最新內容（merge-on-write），套用變更後經
      tempfile＋os.replace 原子落地；全程 threading.Lock 保護。
    - data_path 預設為 in-package data/ticker_map.json（入版控）；
      測試以 tmp_path 注入覆蓋。
    """

    def __init__(self, data_path: Path | None = None) -> None:
        self._path = Path(data_path) if data_path is not None else DATA_PATH
        self._lock = threading.RLock()
        self._cache: dict | None = None
        self._mtime_ns: int | None = None

    @property
    def meta_path(self) -> Path:
        """同步 sidecar（sync_meta.json，gitignored）：last_sync 等執行緒狀態。"""
        return self._path.parent / "sync_meta.json"

    # ------------------------------------------------------------------ read

    def lookup_by_twse(self, code: str) -> TickerEntry | None:
        with self._lock:
            for e in self._load_locked():
                if e.twse_code == code:
                    return e
        return None

    def search(self, query: str) -> list[TickerEntry]:
        """三欄位模糊查詢：公司名稱子串／twse_code／yf_symbol（大小寫不敏感）。"""
        q = query.strip().lower()
        if not q:
            return []
        with self._lock:
            return [
                e for e in self._load_locked()
                if q in e.company_name.lower() or q in e.twse_code.lower() or q in e.yf_symbol.lower()
            ]

    def entries(self) -> list[TickerEntry]:
        with self._lock:
            return sorted(self._load_locked(), key=lambda e: e.twse_code)

    # ----------------------------------------------------------------- write

    def insert(self, entry: TickerEntry) -> None:
        with self._lock:
            self._merge_change(lambda base: self._insert_into(base, entry))

    def delete(self, code: str) -> bool:
        with self._lock:
            removed = False

            def _del(base: dict) -> None:
                nonlocal removed
                if code in base:
                    del base[code]
                    removed = True

            self._merge_change(_del)
            return removed

    def replace(self, entry: TickerEntry) -> None:
        """upsert：存在則覆蓋，不存在則寫入。"""
        with self._lock:
            self._merge_change(lambda base: base.__setitem__(entry.twse_code, entry.to_dict()))

    # -------------------------------------------------------------- internal

    @staticmethod
    def _insert_into(base: dict, entry: TickerEntry) -> None:
        if entry.twse_code in base:
            raise DuplicateTwseCodeError(f"twse_code {entry.twse_code} 已存在")
        base[entry.twse_code] = entry.to_dict()

    def _read_file(self) -> dict | None:
        if not self._path.exists():
            return None
        return json.loads(self._path.read_text(encoding="utf-8"))

    def _load_locked(self) -> list[TickerEntry]:
        mtime = self._path.stat().st_mtime_ns if self._path.exists() else None
        if self._cache is not None and mtime == self._mtime_ns:
            return [TickerEntry.from_dict(e) for e in self._cache["entries"]]
        doc = self._read_file()
        if doc is None:
            doc = {"schema_version": SCHEMA_VERSION, "entries": []}
        self._cache = doc
        self._mtime_ns = mtime
        return [TickerEntry.from_dict(e) for e in doc.get("entries", [])]

    def _merge_change(self, mutate: Callable[[dict], None]) -> None:
        """重讀磁碟最新 entries 成 {code: raw}，套用 mutate 後原子寫回。"""
        on_disk = self._read_file()
        base: dict[str, dict] = {}
        if on_disk is not None:
            for raw in on_disk.get("entries", []):
                base[raw["twse_code"]] = raw
        mutate(base)
        doc = {"schema_version": SCHEMA_VERSION, "entries": list(base.values())}
        self._atomic_write(doc)
        self._cache = doc
        self._mtime_ns = self._path.stat().st_mtime_ns

    def _atomic_write(self, doc: dict) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp = tempfile.mkstemp(dir=str(self._path.parent), suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(doc, fh, ensure_ascii=False, indent=2)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self._path)
        except BaseException:
            try:
                os.unlink(tmp)
            except OSError:
                pass
            raise
