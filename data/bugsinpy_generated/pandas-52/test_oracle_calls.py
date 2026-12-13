import pandas as pd
import numpy as np
import pytest


def test_seriesgroupby_nunique_datetime_dropna_true():
    # Series with datetime values including NaT (None) to trigger the try branch
    dates = pd.to_datetime(["2021-01-01", "2021-01-01", None, "2021-01-02", "2021-01-02"])
    ser = pd.Series(dates)
    # Group by the series itself; this creates a SeriesGroupBy instance
    result = ser.groupby(ser).nunique(dropna=True)
    # The call itself is the recording; no assertions needed
    # Expected behavior: each distinct datetime (including NaT) counted once,
    # NaT excluded because dropna=True
    # The test passes if the function runs without error.


def test_seriesgroupby_nunique_object_dropna_false():
    # Series with object dtype (strings) and NaN to trigger the except branch
    values = pd.Series(["apple", "banana", np.nan, "apple", "banana", np.nan], dtype=object)
    result = values.groupby(values).nunique(dropna=False)
    # With dropna=False, NaN should be counted as a distinct value per group.
    # The test passes if the function executes the TypeError path and returns.


def test_dataframegroupby_nunique_default():
    # DataFrame with mixed dtypes to exercise DataFrameGroupBy.nunique
    df = pd.DataFrame({
        "grp": ["A", "A", "B", "B", "C", "C"],
        "num": [1, 1, 2, np.nan, 3, 3],
        "obj": ["x", "x", "y", None, "z", "z"],
        "date": pd.to_datetime(["2020-01-01", "2020-01-01", None, "2020-01-02", "2020-01-03", "2020-01-03"]),
    })
    # Group by 'grp' and compute nunique; this will internally call SeriesGroupBy.nunique
    result = df.groupby("grp").nunique()
    # No assertions; just ensure the call runs through both the try and except paths.


def test_dataframegroupby_nunique_as_index_false():
    # Verify that as_index=False path works and still triggers the underlying SeriesGroupBy logic
    df = pd.DataFrame({
        "key": ["k1", "k1", "k2", "k2"],
        "val": [np.nan, 1, 2, 2],
    })
    result = df.groupby("key", as_index=False).nunique()
    # The result should be a DataFrame with a default integer index.
    # The test passes if the function completes without raising.
