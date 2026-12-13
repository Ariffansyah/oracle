import pytest
import pandas as pd
import numpy as np
from pandas.core.indexes.period import PeriodIndex, Period

# Helper to create a simple PeriodIndex and associated Series
def make_index_and_series():
    # Create a PeriodIndex with monthly frequency
    idx = PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    ser = pd.Series([10, 20, 30], index=idx)
    return idx, ser


def test_get_value_catches_typeerror_and_parses():
    """_get_string_slice raises TypeError, which is caught, then parsing succeeds."""
    idx, ser = make_index_and_series()

    # Monkey‑patch _get_string_slice to raise TypeError for the specific key
    original = idx._get_string_slice
    def raise_typeerror(key):
        raise TypeError("forced type error")
    idx._get_string_slice = raise_typeerror

    # The key "2020-02" parses to a Period with the same frequency as the index
    result = idx.get_value(ser, "2020-02")
    assert result == 20

    # Restore method (not strictly necessary for this isolated test)
    idx._get_string_slice = original


def test_get_value_catches_typeerror_and_raises_keyerror():
    """_get_string_slice raises TypeError, parsing yields a period of different frequency, leading to KeyError."""
    # Use a daily frequency index; a yearly string will have a different resolution
    idx = PeriodIndex(["2020-01-01", "2020-01-02"], freq="D")
    ser = pd.Series([1, 2], index=idx)

    # Force TypeError from _get_string_slice
    idx._get_string_slice = lambda key: (_ for _ in ()).throw(TypeError("forced"))

    # "2020" parses to a yearly period, which does not match daily frequency -> KeyError
    with pytest.raises(KeyError):
        idx.get_value(ser, "2020")


def test_get_value_overflow_error_propagates():
    """When _get_string_slice raises OverflowError it is no longer caught and propagates."""
    idx, ser = make_index_and_series()
    idx._get_string_slice = lambda key: (_ for _ in ()).throw(OverflowError("forced overflow"))
    with pytest.raises(OverflowError):
        idx.get_value(ser, "any-key")


def test_get_loc_catches_typeerror_and_parses():
    """_get_string_slice raises TypeError, which is caught, then parsing succeeds and location is returned."""
    idx, _ = make_index_and_series()
    # Force TypeError from _get_string_slice
    idx._get_string_slice = lambda key: (_ for _ in ()).throw(TypeError("forced"))
    loc = idx.get_loc("2020-03")
    # The location of "2020-03" should be 2 (zero‑based)
    assert loc == 2


def test_get_loc_overflow_error_propagates():
    """When _get_string_slice raises OverflowError it is no longer caught in get_loc and propagates."""
    idx, _ = make_index_and_series()
    idx._get_string_slice = lambda key: (_ for _ in ()).throw(OverflowError("forced overflow"))
    with pytest.raises(OverflowError):
        idx.get_loc("any-key")
