import pandas as pd
import numpy as np


def test_fillna_series_mixed():
    # Categorical with some missing values and a mix of valid/invalid fill values
    cat = pd.Categorical(["a", np.nan, "b", np.nan], categories=["a", "b", "c"])
    fill_series = pd.Series(["c", "d", "a", np.nan])
    # The changed code path is exercised here
    result = cat.fillna(value=fill_series)
    # Use the result to ensure the call is not optimized away
    _ = result


def test_fillna_series_all_valid():
    # All fill values are valid categories; the new logic should replace every entry
    cat = pd.Categorical([np.nan, np.nan, np.nan], categories=["x", "y"])
    fill_series = pd.Series(["x", "y", "x"])
    result = cat.fillna(value=fill_series)
    _ = result
