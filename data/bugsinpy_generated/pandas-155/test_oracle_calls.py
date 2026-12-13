import pandas as pd
from pandas.core.window.rolling import Rolling

def _make_df():
    return pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})

def test_rolling_on_none_axis0():
    df = _make_df()
    r = Rolling(df, window=2, on=None, axis=0)
    _ = r._on

def test_rolling_on_none_axis1():
    df = _make_df()
    r = Rolling(df, window=2, on=None, axis=1)
    _ = r._on

def test_rolling_on_valid_column():
    df = _make_df()
    r = Rolling(df, window=2, on="A")
    _ = r._on

def test_rolling_on_invalid_column():
    df = _make_df()
    r = Rolling(df, window=2, on="C")
    _ = r._on
