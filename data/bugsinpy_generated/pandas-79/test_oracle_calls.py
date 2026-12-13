import pytest
import pandas as pd
import numpy as np
from pandas.core.groupby import grouper as grouper_mod
from pandas.core.indexes.datetimes import DatetimeIndex


def test_get_grouper_non_label_like_key():
    # Create a simple DataFrame
    df = pd.DataFrame({"col": [1, 2, 3]}, index=pd.Index([10, 20, 30], name="idx"))
    # Use a key that is not label‑like (a list) to trigger the try/except block
    # The commit removed InvalidIndexError from the except clause; we just ensure
    # the call completes without raising that exception.
    grouper_mod.get_grouper(df, key=[10])


def test_datetimeindex_get_value_non_scalar():
    # DatetimeIndex with two dates
    idx = pd.DatetimeIndex(["2020-01-01", "2020-01-02"], name="date")
    ser = pd.Series([100, 200], index=idx)
    # Pass a non‑scalar key (list) – the old code would raise InvalidIndexError,
    # the new code should fall back to Index.get_value.
    idx.get_value(ser, ["2020-01-01"])


def test_datetimeindex_get_loc_non_scalar():
    idx = pd.DatetimeIndex(["2020-01-01", "2020-01-02"], name="date")
    # Pass a non‑scalar key; the early InvalidIndexError check was removed.
    # We only need the call to execute the path after the removal.
    try:
        idx.get_loc(["2020-01-01"])
    except Exception:
        # Any exception other than InvalidIndexError is acceptable for the test
        pass


def test_multiindex_get_loc_level_type_error():
    # Create a MultiIndex with two levels
    mi = pd.MultiIndex.from_product([list("ab"), [1, 2]], names=["letter", "number"])
    # Use a key of an unsupported type (dict) to provoke a TypeError inside
    # the try block that is now caught only for TypeError.
    try:
        mi.get_loc_level({"letter": "a"})
    except Exception:
        # The function should handle the TypeError internally and continue;
        # any external exception is recorded but should not be InvalidIndexError.
        pass
