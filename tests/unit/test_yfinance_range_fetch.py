"""T7 tests: bawan/sources/yfinance range-fetch module.

Specs: bawan.sources.yfinance.range-fetch, bawan.sources.yfinance.dependency-policy
Design: docs/superwagui/specs/2026-12-31-longrange-price-yfinance-design.md §6.2/§6.5/§6.6/§7

Mock 邊界：sys.modules["yfinance"] 以 fake Ticker 模組替換（conftest 的
block_network 契約保證無真實網路）；dependency-policy 直接以 tomllib 斷言
pyproject.toml（無既有 config-test 先例，此為第一條）。
"""

from __future__ import annotations

import importlib
import subprocess
import sys
import tomllib
from datetime import date, timedelta
from pathlib import Path
from types import ModuleType

import pandas as pd
import pytest

from bawan.sources.yfinance import daily_bars
from bawan.sources.yfinance.daily_bars import (
    EmptyRangeError,
    RangeBar,
    RangeBars,
    RangeEvent,
    RangeFetchError,
    fetch_range,
)

REPO_ROOT = Path(__file__).resolve().parents[2]

START = date(2024, 1, 2)
END = date(2024, 1, 5)


def make_history_df() -> pd.DataFrame:
    """模擬 yfinance history(auto_adjust=False) 的欄位輸出。

    01-04 除息（Dividends=2.0）：Adj Close/Close 比率 R 由 0.98 跳至 1.0
    → factor = R_{e-1}/R_e = 0.98；close_before = 102.0（01-03 raw close）
    → reference = 102.0 × 0.98 = 99.96。
    """
    idx = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04", "2024-01-05"])
    return pd.DataFrame(
        {
            "Open": [100.0, 101.0, 105.0, 106.0],
            "High": [102.0, 103.0, 107.0, 108.0],
            "Low": [99.0, 100.0, 104.0, 105.0],
            "Close": [101.0, 102.0, 103.0, 104.0],
            "Adj Close": [98.98, 99.96, 103.0, 104.0],
            "Volume": [1000.0, 2000.0, 3000.0, 4000.0],
            "Dividends": [0.0, 0.0, 2.0, 0.0],
            "Stock Splits": [0.0, 0.0, 0.0, 0.0],
        },
        index=idx,
    )


@pytest.fixture
def fake_yf(monkeypatch):
    """sys.modules["yfinance"] 換成 fake Ticker；holder 可注入自訂 df/例外。"""
    holder: dict = {"df": None, "exc": None, "calls": {}}

    class FakeTicker:
        def __init__(self, symbol):
            holder["calls"]["symbol"] = symbol

        def history(self, start=None, end=None, **kwargs):
            holder["calls"].update(start=start, end=end, **kwargs)
            if holder["exc"] is not None:
                raise holder["exc"]
            return make_history_df() if holder["df"] is None else holder["df"]

    fake = ModuleType("yfinance")
    fake.Ticker = FakeTicker
    monkeypatch.setitem(sys.modules, "yfinance", fake)
    return holder


class TestFetchRange:
    def test_returns_native_types_and_call_args(self, fake_yf):
        result = fetch_range("2330.TW", START, END)
        assert isinstance(result, RangeBars)
        assert result.symbol == "2330.TW"
        assert result.start == START
        assert result.end == END
        assert isinstance(result.as_of, date)
        # history 呼叫契約：整段一次抓、end+1 日（exclusive）、日線、raw 模式
        calls = fake_yf["calls"]
        assert calls["symbol"] == "2330.TW"
        assert calls["start"] == START
        assert calls["end"] == END + timedelta(days=1)
        assert calls["interval"] == "1d"
        assert calls["auto_adjust"] is False
        # 原生型別：datetime.date / float，不得外洩 pd.Timestamp / numpy 純量
        days = [b.day for b in result.bars]
        assert days == [date(2024, 1, 2), date(2024, 1, 3), date(2024, 1, 4), date(2024, 1, 5)]
        first = result.bars[0]
        assert isinstance(first, RangeBar)
        assert first.open == 100.0
        assert first.close == 101.0
        assert first.volume == 1000.0
        # 調整因子序列與 bars 對齊（R = AdjClose/Close；01-05 無事件 → 1.0）
        assert len(result.adjustments) == len(result.bars)
        assert result.adjustments[0] == pytest.approx(98.98 / 101.0)
        assert result.adjustments[-1] == pytest.approx(1.0)

    def test_event_dividend_day_synthesis(self, fake_yf):
        result = fetch_range("2330.TW", START, END)
        assert len(result.events) == 1
        ev = result.events[0]
        assert isinstance(ev, RangeEvent)
        assert ev.day == date(2024, 1, 4)
        assert ev.kind == "除息"
        assert ev.close_before == 102.0
        assert ev.factor == pytest.approx(0.98)
        assert ev.reference == pytest.approx(99.96)

    def test_event_kinds_split_and_combined(self, fake_yf):
        df = make_history_df()
        df.loc[df.index[1], "Stock Splits"] = 2.0  # 01-03 僅分割 → 除權
        df.loc[df.index[2], "Stock Splits"] = 1.0  # 01-04 股息＋分割 → 權息
        fake_yf["df"] = df
        result = fetch_range("2330.TW", START, END)
        kinds = {ev.day: ev.kind for ev in result.events}
        assert kinds == {date(2024, 1, 3): "除權", date(2024, 1, 4): "權息"}

    def test_no_event_days_give_empty_events(self, fake_yf):
        df = make_history_df()
        df["Dividends"] = 0.0
        df["Stock Splits"] = 0.0
        fake_yf["df"] = df
        assert fetch_range("2330.TW", START, END).events == []

    def test_nan_dividends_treated_as_zero(self, fake_yf):
        df = make_history_df()
        df.loc[df.index[2], "Dividends"] = float("nan")
        fake_yf["df"] = df
        assert fetch_range("2330.TW", START, END).events == []

    def test_nan_ohlcv_becomes_none(self, fake_yf):
        df = make_history_df()
        df.loc[df.index[1], ["Open", "Close"]] = float("nan")
        fake_yf["df"] = df
        result = fetch_range("2330.TW", START, END)
        assert result.bars[1].open is None
        assert result.bars[1].close is None
        assert result.bars[0].open == 100.0  # 其他列不受影響

    def test_start_after_end_rejected(self, fake_yf):
        with pytest.raises(ValueError):
            fetch_range("2330.TW", END, START)


class TestErrors:
    def test_empty_result_raises_named_error(self, fake_yf):
        fake_yf["df"] = make_history_df().iloc[0:0]
        with pytest.raises(EmptyRangeError):
            fetch_range("9999.TW", START, END)

    def test_upstream_exception_wrapped(self, fake_yf):
        fake_yf["exc"] = RuntimeError("boom")
        with pytest.raises(RangeFetchError):
            fetch_range("2330.TW", START, END)

    def test_missing_yfinance_wrapped(self, monkeypatch):
        # sys.modules 值為 None → import yfinance 擲 ImportError
        monkeypatch.setitem(sys.modules, "yfinance", None)
        with pytest.raises(RangeFetchError):
            fetch_range("2330.TW", START, END)


class TestLazyImport:
    def test_module_import_does_not_pull_yfinance(self):
        # 子行程隔離：import 套件與模組不得把 yfinance 拉進 sys.modules。
        code = (
            "import sys\n"
            "import bawan.sources.yfinance\n"
            "import bawan.sources.yfinance.daily_bars\n"
            "assert 'yfinance' not in sys.modules, 'yfinance 在模組層被載入'\n"
            "print('ok')\n"
        )
        proc = subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True,
            text=True,
            cwd=REPO_ROOT,
            timeout=60,
        )
        assert proc.returncode == 0, proc.stderr

    def test_reload_without_yfinance_succeeds(self, monkeypatch):
        # 模組體無 top-level yfinance 依賴：yfinance 不可用時 reload 仍須成功。
        monkeypatch.setitem(sys.modules, "yfinance", None)
        importlib.reload(daily_bars)


class TestDependencyPolicy:
    def test_yfinance_is_main_dependency(self):
        data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        deps = data["project"]["dependencies"]
        assert any(d.startswith("yfinance") for d in deps), deps

    def test_yfinance_not_in_optional_extras(self):
        data = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        extras = data["project"].get("optional-dependencies", {})
        for name, reqs in extras.items():
            assert not any(r.startswith("yfinance") for r in reqs), f"yfinance 仍在 extra {name}"
