import pandas as pd
import pytest


def test_to_timestamp_with_period_index():
    # Series with a PeriodIndex should succeed and return a Series with DatetimeIndex
    idx = pd.PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    s = pd.Series([1, 2, 3], index=idx)
    # Call the method; should not raise
    result = s.to_timestamp()
    # Ensure the result is a Series and its index is a DatetimeIndex
    assert isinstance(result, pd.Series)
    assert isinstance(result.index, pd.DatetimeIndex)


def test_to_timestamp_with_non_period_index():
    # Series with a non‑PeriodIndex (e.g., RangeIndex) should trigger an AssertionError
    s = pd.Series([1, 2, 3])  # default RangeIndex
    # This call is expected to raise AssertionError after the commit (was TypeError before)
    s.to_timestamp()


def test_to_period_with_datetime_index():
    # Series with a DatetimeIndex should succeed and return a Series with PeriodIndex
    idx = pd.date_range("2020-01-01", periods=3, freq="D")
    s = pd.Series([1, 2, 3], index=idx)
    result = s.to_period()
    assert isinstance(result, pd.Series)
    assert isinstance(result.index, pd.PeriodIndex)


def test_to_period_with_non_datetime_index():
    # Series with a non‑DatetimeIndex (e.g., RangeIndex) should trigger an AssertionError
    s = pd.Series([1, 2, 3])
    s.to_period()
