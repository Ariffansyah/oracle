import pandas as pd
import numpy as np


def test_pct_change_duplicate_index():
    # DataFrame with duplicate index values triggers the removed duplicated-index handling
    idx = [0, 1, 1, 2]
    df = pd.DataFrame({"A": [1, 2, 3, 4]}, index=idx, dtype=float)
    result = df.pct_change()
    _ = result


def test_pct_change_fill_method_none():
    # Series with NaNs, fill_method=None should skip the fillna step
    s = pd.Series([np.nan, 2.0, np.nan, 4.0])
    result = s.pct_change(fill_method=None)
    _ = result


def test_pct_change_with_freq_none():
    # DataFrame with datetime index, freq=None triggers the mask branch
    dates = pd.date_range("2020-01-01", periods=4, freq="D")
    df = pd.DataFrame({"A": [1, np.nan, 3, 4]}, index=dates)
    result = df.pct_change()
    _ = result


def test_pct_change_with_freq_non_none():
    # Providing a frequency skips the mask branch
    dates = pd.date_range("2020-01-01", periods=4, freq="D")
    df = pd.DataFrame({"A": [1, 2, 3, 4]}, index=dates)
    result = df.pct_change(freq="D")
    _ = result
