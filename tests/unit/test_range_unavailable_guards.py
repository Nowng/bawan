"""Review m1：price_range router 三呼叫端的 RangeUnavailableError 守衛測試。

長 range 改造（T13/T14）後 adapter（technical.price_adapter / portfolio.market_adapter）
會把 fetch_adjusted_range 的 RangeUnavailableError 原樣向上 propagates（OTC 無 yfinance
路徑、fallback 逾時等），三個呼叫端必須依各自語意處理、不得讓工具 crashes：
- factor _fetch_close → skipped（鏡像現有 None/empty guard）
- valuation_river _build_river_chart → ValueError「查無價格歷史」（同 empty-frame 訊息型）
- service_risk VaR/beta loop → continue（鏡像現有 insufficient-data guard；VaR 另需把
  weights 對齊到 active tickers——compute_historical_var 以 weights 索引 aligned 欄位，
  被跳過 ticker 會 KeyError，對既有 insufficient-data skip 路徑同樣成立）
"""

from decimal import Decimal

import numpy as np
import pandas as pd
import pytest

from bawan.factor.service import FactorService
from bawan.market_data.services.price_range import RangeUnavailableError
from bawan.portfolio.service_risk import get_beta_exposure, get_historical_var
from bawan.portfolio.types import PositionPayload


def _unavailable(ticker: str) -> RangeUnavailableError:
    return RangeUnavailableError(f"{ticker} 查無價格歷史（測試用 RangeUnavailableError）")


def _price_frame(periods: int = 30, seed: int = 0) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2024-01-02", periods=periods)
    close = 100.0 * np.cumprod(1 + rng.normal(0, 0.01, periods))
    return pd.DataFrame(
        {"Open": close, "High": close, "Low": close, "Close": close, "Volume": 1000},
        index=idx,
    )


def _records(ticker_values: dict[str, list[float]], dates=None) -> list[dict]:
    if dates is None:
        dates = pd.bdate_range("2024-01-02", periods=20)
    return [
        {"ticker": t, "date": d.strftime("%Y-%m-%d"), "value": v}
        for t, vals in ticker_values.items()
        for d, v in zip(dates, vals, strict=False)
    ]


class _SeamAdapter:
    """Seam：指定 ticker 擲 RangeUnavailableError，其餘回 frame（未知 → 空 DataFrame）。"""

    def __init__(self, frames: dict, raising: set[str]) -> None:
        self._frames = frames
        self._raising = set(raising)

    async def get_price_history(self, symbol, start, end):
        if symbol in self._raising:
            raise _unavailable(symbol)
        frame = self._frames.get(symbol)
        return frame.copy() if frame is not None else pd.DataFrame()


# --- factor ------------------------------------------------------------------


async def test_factor_skips_range_unavailable_ticker():
    frames = {"2330": _price_frame(seed=1), "2454": _price_frame(seed=2)}
    service = FactorService(market_data=_SeamAdapter(frames, {"2454"}))
    rng = np.random.default_rng(7)
    records = _records(
        {"2330": rng.normal(size=20).tolist(), "2454": rng.normal(size=20).tolist()}
    )
    result = await service.analyze_ic(records, horizon=5)
    assert result["status"] == "success"
    assert result["skipped_tickers"] == ["2454"]
    assert set(result["tickers"]) == {"2330"}


# --- valuation_river ----------------------------------------------------------


async def test_river_chart_maps_range_unavailable_to_value_error(monkeypatch):
    from bawan.market_data.market import valuation_river

    class _RaisingAdapter:
        def __init__(self, client):
            self._client = client

        async def get_price_history(self, symbol, start, end):
            raise _unavailable(symbol)

    monkeypatch.setattr(valuation_river, "PriceHistoryAdapter", _RaisingAdapter)
    with pytest.raises(ValueError, match="查無價格歷史"):
        await valuation_river._build_river_chart("2330", 3, client=object())


# --- service_risk -------------------------------------------------------------


def _position(ticker: str) -> PositionPayload:
    return PositionPayload(
        ticker=ticker,
        shares=Decimal("1000"),
        average_cost_basis=Decimal("50"),
        total_cost=Decimal("50000"),
        purchase_date="2024-01-02",
    )


class _RiskSeam:
    """Seam：指定 ticker 擲 RangeUnavailableError，其餘回 frame（未知 → None）。"""

    def __init__(self, frames: dict, raising: set[str]) -> None:
        self._frames = frames
        self._raising = set(raising)
        self.calls: list[str] = []

    async def get_price_history(self, ticker, start, end):
        self.calls.append(ticker)
        if ticker in self._raising:
            raise _unavailable(ticker)
        frame = self._frames.get(ticker)
        return frame.copy() if frame is not None else None


async def test_var_all_range_unavailable_returns_zero():
    seam = _RiskSeam({}, {"2330", "2454"})
    result = await get_historical_var(
        seam, [_position("2330"), _position("2454")], window_days=30
    )
    assert result == 0.0
    assert seam.calls == ["2330", "2454"]


async def test_var_mixed_range_unavailable_does_not_crash():
    seam = _RiskSeam({"2330": _price_frame(periods=40, seed=3)}, {"2454"})
    result = await get_historical_var(
        seam, [_position("2330"), _position("2454")], window_days=30
    )
    assert isinstance(result, float)


async def test_beta_mixed_range_unavailable_skips_ticker(monkeypatch):
    async def fake_taiex(start_date, end_date):
        return _price_frame(periods=90, seed=5)

    monkeypatch.setattr("bawan.portfolio.service_risk._fetch_taiex_history", fake_taiex)
    seam = _RiskSeam({"2330": _price_frame(periods=90, seed=6)}, {"2454"})
    result = await get_beta_exposure(
        seam, [_position("2330"), _position("2454")], benchmark="TAIEX"
    )
    assert result["benchmark"] == "TAIEX"
    assert set(result["position_betas"]) == {"2330"}
