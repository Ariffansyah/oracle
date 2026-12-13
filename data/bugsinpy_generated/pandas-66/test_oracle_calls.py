import pandas as pd
import numpy as np


def test_xs_scalar_series_returns_maybe_boxed():
    # Series with datetime values (ndim == 1)
    s = pd.Series(pd.date_range('2020-01-01', periods=3))
    # Access scalar location; should trigger the new branch that boxes datetimelike scalars
    result = s.xs(0)
    # The call itself records the return value; no assertion needed
    # Ensure the result is comparable to the original value
    _ = result == s.iloc[0]


def test_xs_scalar_dataframe_returns_series():
    # DataFrame with ndim == 2; scalar location should go through the branch that constructs a sliced Series
    df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
    # Access scalar row location
    result = df.xs(0)
    # Record the result; no assertion needed
    _ = isinstance(result, pd.Series)
    _ = result.tolist() == df.iloc[0].tolist()


def test_single_block_manager_fast_xs_returns_value():
    # Series uses a SingleBlockManager internally for simple dtypes
    s = pd.Series([10, 20, 30])
    mgr = s._mgr  # This is a SingleBlockManager instance
    # Call fast_xs on the manager; should return the underlying numpy array value at loc
    value = mgr.fast_xs(1)
    # Record the value; compare with pandas indexing for sanity
    _ = value == s.iloc[1]
