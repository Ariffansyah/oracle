import numpy as np
import pandas as pd
from pandas.core.dtypes import cast as cast_mod


def test_datetime64_to_int64_with_nat():
    # datetime64 array containing a NaT value
    arr = np.array(["2020-01-01", "NaT"], dtype="datetime64[ns]")
    # Should no longer raise, but return a view as int64
    result = cast_mod.astype_nansafe(arr, np.int64)
    assert result.dtype == np.int64
    # NaT is represented by the minimum int64 value
    assert result[1] == np.iinfo(np.int64).min
    # Non‑NaT value should be the correct timestamp integer
    expected_int = arr[0].astype(np.int64)
    assert result[0] == expected_int


def test_timedelta64_to_int64_with_nat():
    # timedelta64 array containing a NaT value
    arr = np.array(["1 days", "NaT"], dtype="timedelta64[ns]")
    result = cast_mod.astype_nansafe(arr, np.int64)
    assert result.dtype == np.int64
    # NaT is represented by the minimum int64 value
    assert result[1] == np.iinfo(np.int64).min
    # Non‑NaT value should be the correct timedelta integer
    expected_int = arr[0].astype(np.int64)
    assert result[0] == expected_int


def test_datetime64_to_int64_without_nat():
    # datetime64 array without NaT values
    arr = np.array(["2020-01-01", "2020-01-02"], dtype="datetime64[ns]")
    result = cast_mod.astype_nansafe(arr, np.int64)
    assert result.dtype == np.int64
    # Verify conversion matches NumPy's view
    assert np.array_equal(result, arr.view(np.int64))


def test_timedelta64_to_int64_without_nat():
    # timedelta64 array without NaT values
    arr = np.array(["1 days", "2 days"], dtype="timedelta64[ns]")
    result = cast_mod.astype_nansafe(arr, np.int64)
    assert result.dtype == np.int64
    assert np.array_equal(result, arr.view(np.int64))
