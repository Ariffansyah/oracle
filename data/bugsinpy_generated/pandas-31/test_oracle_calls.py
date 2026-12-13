import pytest
import pandas as pd
import numpy as np

# Helper to create a simple GroupBy object that will invoke the internal
# pre_processor logic used by GroupBy.quantile. We group all values under the
# same key so that the operation is performed on the whole array.

def make_groupby(series: pd.Series) -> pd.core.groupby.generic.SeriesGroupBy:
    # Use a constant key list of the same length as the series.
    keys = [0] * len(series)
    return series.groupby(keys)


def test_pre_processor_object_dtype_raises_type_error():
    # Object dtype (strings) should raise a TypeError inside pre_processor.
    s = pd.Series(["a", "b", "c"], dtype=object)
    gb = make_groupby(s)
    with pytest.raises(TypeError):
        # quantile triggers the internal pre_processor call.
        gb.quantile(0.5)


def test_pre_processor_integer_dtype_returns_result():
    # Integer dtype should follow the integer branch (inference = np.int64).
    s = pd.Series([1, 2, 3, 4], dtype="int64")
    gb = make_groupby(s)
    # No exception should be raised; we just ensure the call succeeds.
    result = gb.quantile(0.5)
    # The result should be a scalar (the median of the integers).
    assert result == 2.5


def test_pre_processor_datetime64_dtype_returns_result():
    # Datetime64 dtype should follow the datetime branch.
    dates = pd.date_range("2021-01-01", periods=4, freq="D")
    s = pd.Series(dates)
    gb = make_groupby(s)
    result = gb.quantile(0.5)
    # The median of the four dates is the midpoint between the 2nd and 3rd.
    expected = dates[1] + (dates[2] - dates[1]) / 2
    assert result == expected


def test_pre_processor_float_dtype_default_branch():
    # Float dtype should hit the default branch (no inference change).
    s = pd.Series([1.1, 2.2, 3.3, 4.4], dtype="float64")
    gb = make_groupby(s)
    result = gb.quantile(0.5)
    assert result == 2.75
