"""Tests for maverick.platform.serde."""
# P3d port: verbatim from maverick-mcp/tests/platform/test_serde.py (spec node bawan.platform.serde).
# Import adaptations per docs/porting/p3d-porting-contract.md §1; all other lines identical.

import json
import logging
import warnings
from datetime import UTC, datetime
from typing import cast

import numpy as np
import pandas as pd
import pytest
from pandas.errors import Pandas4Warning

from bawan.platform.serde import deserialize, ensure_timezone_naive, serialize


def _ohlcv() -> pd.DataFrame:
    idx = pd.date_range("2026-01-02", periods=5, freq="D", name="date")
    return pd.DataFrame(
        {
            "Open": np.linspace(10, 14, 5),
            "Close": np.linspace(10.5, 14.5, 5),
            "Volume": np.arange(5, dtype=np.int64) * 1000,
        },
        index=idx,
    )


def test_dataframe_round_trip_preserves_everything():
    df = _ohlcv()
    result = deserialize(serialize(df))
    pd.testing.assert_frame_equal(result, df)


def test_dataframe_payload_is_compressed():
    df = pd.concat([_ohlcv()] * 200)
    payload = serialize(df)
    assert len(payload) < df.memory_usage(deep=True).sum()


def test_dict_of_dataframes_round_trip():
    data = {"AAPL": _ohlcv(), "MSFT": _ohlcv() * 2}
    result = deserialize(serialize(data))
    assert set(result) == {"AAPL", "MSFT"}
    pd.testing.assert_frame_equal(result["AAPL"], data["AAPL"])


def test_plain_structures_round_trip():
    value = {"a": [1, 2, 3], "b": "text", "c": {"nested": True}, "d": 1.5}
    assert deserialize(serialize(value)) == value


def test_json_fallback_types():
    stamp = datetime(2026, 7, 18, 12, 0, tzinfo=UTC)
    value = {"when": stamp, "tags": {"x", "y"}, "series": pd.Series([1, 2, 3])}
    result = deserialize(serialize(value))
    assert "2026-07-18" in str(result["when"])
    assert sorted(result["tags"]) == ["x", "y"]
    assert list(result["series"]) == [1, 2, 3]


def test_msgpack_failure_logs_debug_and_falls_back_to_json(caplog):
    # 0.9: a lone surrogate cannot be UTF-8 encoded by msgpack, but JSON
    # escapes it. Pack failure must not be silently swallowed — log at
    # debug level while keeping the graceful JSON fallback.
    value = "\ud800"
    with caplog.at_level(logging.DEBUG, logger="bawan.platform.serde"):
        result = serialize(value)
    assert result == json.dumps(value).encode("utf-8")
    assert any(
        record.levelno == logging.DEBUG and "msgpack" in record.getMessage()
        for record in caplog.records
    )


def test_timezone_aware_index_normalized():
    df = _ohlcv()
    df.index = cast(pd.DatetimeIndex, df.index).tz_localize("US/Eastern")
    naive = ensure_timezone_naive(df)
    assert cast(pd.DatetimeIndex, naive.index).tz is None
    round_tripped = deserialize(serialize(df))
    assert round_tripped.index.tz is None


def test_corrupted_zlib_payload_raises_value_error():
    # Valid zlib header (CMF 0x78 with a checksum-valid FLG byte) followed
    # by bytes that are neither real zlib, msgpack, nor JSON.
    payload = bytes([0x78, 0x9C]) + b"not-real-zlib-body-\xff\x00garbage"
    with pytest.raises(ValueError):
        deserialize(payload)


def test_dataframe_with_datetime_column_round_trips():
    df = _ohlcv()
    df["as_of"] = pd.date_range("2026-02-01", periods=5, freq="D")
    result = deserialize(serialize(df))
    assert list(result["as_of"]) == list(df["as_of"])
    assert list(result["Open"]) == list(df["Open"])


def test_infer_freq_regular_index_does_not_warn_pandas4():
    # Phase 0 item 0.11: pandas 3.x warns that infer_freq will return a
    # BaseOffset instead of a string (Pandas4Warning). serde opts into the
    # future behavior, so a regular daily index must round-trip warning-free.
    df = _ohlcv()
    with warnings.catch_warnings():
        warnings.simplefilter("error", Pandas4Warning)
        result = deserialize(serialize(df))
    pd.testing.assert_frame_equal(result, df)


def test_infer_freq_json_envelope_does_not_warn_pandas4():
    # The JSON-envelope fallback path (non-index datetime64 column forces
    # msgpack failure) infers the index frequency the same way; it must also
    # be warning-free.
    df = _ohlcv()
    df["as_of"] = pd.date_range("2026-02-01", periods=5, freq="D")
    with warnings.catch_warnings():
        warnings.simplefilter("error", Pandas4Warning)
        result = deserialize(serialize(df))
    assert list(result["as_of"]) == list(df["as_of"])
