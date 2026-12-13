import pandas as pd
import pytest

# Tests for the changes in pandas.core.indexes.datetimelike.DatetimeIndexOpsMixin
# The commit modifies the behavior of .take and .repeat to preserve the frequency
# for PeriodIndex (period dtype) and to reset it otherwise.

def test_take_period_index_preserves_freq():
    # Create a PeriodIndex with a monthly frequency
    idx = pd.PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    # Use a list of indices that does not correspond to a simple slice
    result = idx.take([2, 0])
    # The frequency should be preserved after the take operation
    assert result.freq == idx.freq
    # Verify the values are taken correctly
    expected = pd.PeriodIndex(["2020-03", "2020-01"], freq="M")
    pd.testing.assert_index_equal(result, expected)


def test_take_datetime_index_freq_reset():
    # Create a DatetimeIndex (non‑period dtype) which has no explicit freq
    idx = pd.DatetimeIndex(["2020-01-01", "2020-01-02", "2020-01-03"])
    result = idx.take([2, 0])
    # For non‑period dtypes the freq should be None after take
    assert result.freq is None
    expected = pd.DatetimeIndex(["2020-01-03", "2020-01-01"])
    pd.testing.assert_index_equal(result, expected)


def test_repeat_period_index_preserves_freq():
    # PeriodIndex with a daily frequency
    idx = pd.PeriodIndex(["2020-01-01", "2020-01-02"], freq="D")
    result = idx.repeat(2)
    # Frequency should be preserved after repeat
    assert result.freq == idx.freq
    # Expected repeated values
    expected = pd.PeriodIndex([
        "2020-01-01", "2020-01-01",
        "2020-01-02", "2020-01-02"
    ], freq="D")
    pd.testing.assert_index_equal(result, expected)


def test_repeat_datetime_index_freq_reset():
    # DatetimeIndex (non‑period) without an explicit freq
    idx = pd.DatetimeIndex(["2020-01-01", "2020-01-02"])
    result = idx.repeat(3)
    # Frequency should be None after repeat for non‑period dtypes
    assert result.freq is None
    expected = pd.DatetimeIndex([
        "2020-01-01", "2020-01-01", "2020-01-01",
        "2020-01-02", "2020-01-02", "2020-01-02"
    ])
    pd.testing.assert_index_equal(result, expected)
