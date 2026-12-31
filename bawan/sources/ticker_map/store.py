"""ISIN 公開對照表 store：lazy 載入、mtime 變更偵測、原子寫入（tmp＋os.replace）、
merge-on-write（重讀最新檔再套用變更、不覆蓋外部編輯）、threading.Lock 保護。

Specs: bawan.sources.ticker-map.entry-schema, bawan.sources.ticker-map.store-ops
設計：docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.1
"""

from __future__ import annotations

import json
import logging
import os
import tempfile
import threading
from collections.abc import Callable
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

DATA_PATH = Path(__file__).resolve().parent / "data" / "ticker_map.json"

SCHEMA_VERSION = 1
_MARKETS = frozenset({"上市", "上櫃", "興櫃"})
_ORIGINS = frozenset({"manual", "isin_sync"})

logger = logging.getLogger(__name__)

# freshness guard（spec bawan.sources.ticker-map.freshness-guard）
STALE_AFTER_DAYS = 7
COOLDOWN_MINUTES = 30
_TPE = timezone(timedelta(hours=8))


def _now_ts() -> str:
    """台北時區 ISO8601（秒精度）。"""
    return datetime.now(_TPE).isoformat(timespec="seconds")


def _parse_ts(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return None
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=_TPE)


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

    def __init__(
        self,
        data_path: Path | None = None,
        sync_fn: Callable[[TickerMapStore], None] | None = None,
    ) -> None:
        self._path = Path(data_path) if data_path is not None else DATA_PATH
        self._lock = threading.RLock()
        self._sync_lock = threading.Lock()
        self._sync_fn = sync_fn
        self._cache: dict | None = None
        self._mtime_ns: int | None = None

    @property
    def meta_path(self) -> Path:
        """同步 sidecar（sync_meta.json，gitignored）：last_sync 等執行緒狀態。"""
        return self._path.parent / "sync_meta.json"

    # ------------------------------------------------------------------ read

    def lookup_by_twse(
        self, code: str, sync_fn: Callable[[TickerMapStore], None] | None = None
    ) -> TickerEntry | None:
        self.ensure_fresh(sync_fn)  # 鎖外守衛：同步不持 _lock
        with self._lock:
            for e in self._load_locked():
                if e.twse_code == code:
                    return e
        return None

    def search(
        self, query: str, sync_fn: Callable[[TickerMapStore], None] | None = None
    ) -> list[TickerEntry]:
        """三欄位模糊查詢：公司名稱子串／twse_code／yf_symbol（大小寫不敏感）。"""
        self.ensure_fresh(sync_fn)
        q = query.strip().lower()
        if not q:
            return []
        with self._lock:
            return [
                e for e in self._load_locked()
                if q in e.company_name.lower() or q in e.twse_code.lower() or q in e.yf_symbol.lower()
            ]

    def resolve_yf_symbol(self, code: str) -> str | list[str]:
        """執行期後綴解析（spec bawan.sources.ticker-map.symbol-resolution）。

        表內命中 → 回傳 stored yf_symbol（delisted 項目仍回傳——可用性由
        呼叫端決定）；表內未命中 → 回傳候選清單 [.TW, .TWO]（依序），供
        路由器探測。精確代號比對；freshness 守衛在查詢入口
        lookup_by_twse/search，此處不重複觸發同步。
        """
        with self._lock:
            for e in self._load_locked():
                if e.twse_code == code:
                    return e.yf_symbol
        return [f"{code}.TW", f"{code}.TWO"]

    def entries(self) -> list[TickerEntry]:
        with self._lock:
            return sorted(self._load_locked(), key=lambda e: e.twse_code)

    # ------------------------------------------------------ freshness guard

    def ensure_fresh(
        self, sync_fn: Callable[[TickerMapStore], None] | None = None
    ) -> bool:
        """查詢入口 freshness 守衛。

        - last_sync 空或 >7 天 → 觸發同步（阻擋式、single-flight）。
        - 同步失敗 → 記錄 last_sync_attempt（30 分鐘冷卻）＋log warning，
          服務舊資料，绝不 raise（查詢永不被阻斷）。
        - 回傳 True＝資料新鲜或剛同步成功；False＝冷卻/進行中/失敗。
        """
        meta = self._read_meta()
        now = datetime.now(_TPE)
        last_sync = _parse_ts(meta.get("last_sync"))
        if last_sync is not None and now - last_sync <= timedelta(days=STALE_AFTER_DAYS):
            return True
        last_attempt = _parse_ts(meta.get("last_sync_attempt"))
        if last_attempt is not None and now - last_attempt < timedelta(
            minutes=COOLDOWN_MINUTES
        ):
            return False
        if not self._sync_lock.acquire(blocking=False):
            return False  # single-flight：另一同步進行中
        try:
            fn = sync_fn or self._sync_fn
            if fn is None:
                # lazy import：避免循環；呼叫時讀 module attr → monkeypatch 可注入
                from .sync import sync_official

                fn = sync_official
            fn(self)
        except Exception as exc:  # 同步失敗绝不阻擋查詢（含 offline 測試 guard）
            logger.warning("ticker_map ISIN 同步失敗，服務舊資料（30 分鐘冷卻）: %s", exc)
            self._write_meta({"last_sync_attempt": _now_ts()})
            return False
        finally:
            self._sync_lock.release()
        self._write_meta({"last_sync": _now_ts()})
        return True

    def _read_meta(self) -> dict:
        try:
            data = json.loads(self.meta_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}
        return data if isinstance(data, dict) else {}

    def _write_meta(self, patch: dict) -> None:
        """read-modify-write sidecar（保留 last_sync_attempt 等其他栏位）。

        Review m2：寫入序列（mkdir/mkstemp/write/replace）全程入 try——sidecar 僅為
        同步狀態 metadata，OSError（唯讀挂载/磁碟滿）绝不升級為查詢失敗
        （ensure_fresh「never raise」語意）：failure→log warning＋吞掉；
        非 OSError（程式錯誤等）仍 cleanup tmp 並 propagates。
        """
        meta = self._read_meta()
        meta.update(patch)
        tmp: str | None = None
        try:
            self.meta_path.parent.mkdir(parents=True, exist_ok=True)
            fd, tmp = tempfile.mkstemp(dir=str(self.meta_path.parent), suffix=".tmp")
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(meta, fh, ensure_ascii=False)
                fh.write("\n")
                fh.flush()
                os.fsync(fh.fileno())
            os.replace(tmp, self.meta_path)
        except OSError as exc:
            logger.warning("ticker_map sidecar 寫入失敗（不阻擋查詢）: %s", exc)
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
        except BaseException:
            if tmp is not None:
                try:
                    os.unlink(tmp)
                except OSError:
                    pass
            raise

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
