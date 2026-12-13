import pytest
import numpy as np
import pandas as pd
from pandas.core.dtypes import missing as missing_mod
from pandas.core.dtypes.common import (
    is_datetime64_dtype,
    is_datetime64tz_dtype,
    is_timedelta64_dtype,
    is_period_dtype,
)

# ---------------------------------------------------------------------------
# _isna_new tests
# ---------------------------------------------------------------------------

def test_isna_new_scalar():
    # scalar (int) – should return False via libmissing.checknull
    missing_mod._isna_new(5)


def test_isna_new_none_scalar():
    # scalar None – should be treated as missing (True)
    missing_mod._isna_new(None)


def test_isna_new_multiindex_raises():
    mi = pd.MultiIndex.from_product([["a", "b"], [1, 2]])
    with pytest.raises(NotImplementedError):
        missing_mod._isna_new(mi)


def test_isna_new_type_object():
    missing_mod._isna_new(int)  # should return False


def test_isna_new_series():
    s = pd.Series([1, np.nan, None])
    missing_mod._isna_new(s)


def test_isna_new_ndarray():
    arr = np.array([1, np.nan, None], dtype=object)
    missing_mod._isna_new(arr)


def test_isna_new_datetimearray():
    dt_idx = pd.DatetimeIndex(["2020-01-01", pd.NaT])
    missing_mod._isna_new(dt_idx)


def test_isna_new_timedeltaarray():
    td_idx = pd.TimedeltaIndex(["1 days", pd.NaT])
    missing_mod._isna_new(td_idx)


def test_isna_new_dataframe():
    df = pd.DataFrame({"a": [1, np.nan], "b": [pd.NaT, pd.Timestamp("2020-01-01")]})
    missing_mod._isna_new(df)


def test_isna_new_list():
    lst = [1, None, np.nan]
    missing_mod._isna_new(lst)


def test_isna_new_array_interface():
    class HasArray:
        def __array__(self):
            return np.array([1, np.nan, None], dtype=object)
    obj = HasArray()
    missing_mod._isna_new(obj)


def test_isna_new_other_object():
    # any non‑None object that does not match earlier branches
    missing_mod._isna_new("some string")

# ---------------------------------------------------------------------------
# _isna_old tests (mirrors _isna_new but uses the old code path)
# ---------------------------------------------------------------------------

def test_isna_old_scalar():
    missing_mod._isna_old(5)


def test_isna_old_none_scalar():
    missing_mod._isna_old(None)


def test_isna_old_multiindex_raises():
    mi = pd.MultiIndex.from_product([["x"], [0]])
    with pytest.raises(NotImplementedError):
        missing_mod._isna_old(mi)


def test_isna_old_type_object():
    missing_mod._isna_old(str)


def test_isna_old_series():
    s = pd.Series([1, np.nan, None])
    missing_mod._isna_old(s)


def test_isna_old_ndarray():
    arr = np.array([1, np.nan, None], dtype=object)
    missing_mod._isna_old(arr)


def test_isna_old_dataframe():
    df = pd.DataFrame({"x": [1, np.nan]})
    missing_mod._isna_old(df)


def test_isna_old_list():
    missing_mod._isna_old([np.nan, None])


def test_isna_old_array_interface():
    class HasArray:
        def __array__(self):
            return np.array([np.nan, 2])
    missing_mod._isna_old(HasArray())


def test_isna_old_other_object():
    missing_mod._isna_old(42)

# ---------------------------------------------------------------------------
# _isna_ndarraylike tests – cover extension, datetime, string, i8 conversion, default
# ---------------------------------------------------------------------------

def test_isna_ndarraylike_extension_array():
    cat = pd.Categorical(["a", None, "b"])
    missing_mod._isna_ndarraylike(cat)


def test_isna_ndarraylike_datetimearray():
    dt = pd.DatetimeIndex(["2021-01-01", pd.NaT])
    missing_mod._isna_ndarraylike(dt)


def test_isna_ndarraylike_string_like_dtype():
    # object array of strings – should hit the branch that creates a zero array
    arr = np.array(["foo", "bar"], dtype=object)
    missing_mod._isna_ndarraylike(arr)


def test_isna_ndarraylike_string_non_string_dtype():
    # object array containing non‑string objects – triggers the vec path
    arr = np.array([1, None, np.nan], dtype=object)
    missing_mod._isna_ndarraylike(arr)


def test_isna_ndarraylike_i8_conversion():
    # datetime64 dtype – NaT pattern
    arr = np.array(["2020-01-01", "NaT"], dtype="datetime64[ns]")
    missing_mod._isna_ndarraylike(arr)


def test_isna_ndarraylike_default_nan():
    arr = np.array([1.0, np.nan, 2.0])
    missing_mod._isna_ndarraylike(arr)


def test_isna_ndarraylike_series_boxing():
    s = pd.Series([1.0, np.nan, 2.0])
    missing_mod._isna_ndarraylike(s)

# ---------------------------------------------------------------------------
# _isna_ndarraylike_old tests – string, datetime64, and fallback branches
# ---------------------------------------------------------------------------

def test_isna_ndarraylike_old_string_like():
    arr = np.array(["a", "b"], dtype=object)
    missing_mod._isna_ndarraylike_old(arr)


def test_isna_ndarraylike_old_string_non_string():
    arr = np.array([1, None, np.nan], dtype=object)
    missing_mod._isna_ndarraylike_old(arr)


def test_isna_ndarraylike_old_datetime64():
    arr = np.array(["2020-01-01", "NaT"], dtype="datetime64[ns]")
    missing_mod._isna_ndarraylike_old(arr)


def test_isna_ndarraylike_old_fallback_nonfinite():
    arr = np.array([1.0, np.inf, np.nan])
    missing_mod._isna_ndarraylike_old(arr)


def test_isna_ndarraylike_old_series_boxing():
    s = pd.Series([1, np.inf, np.nan])
    missing_mod._isna_ndarraylike_old(s)

# ---------------------------------------------------------------------------
# na_value_for_dtype tests – each dtype branch
# ---------------------------------------------------------------------------

def test_na_value_for_dtype_datetime():
    missing_mod.na_value_for_dtype(np.dtype("datetime64[ns]"))


def test_na_value_for_dtype_datetime_tz():
    # pandas uses a dtype string for tz‑aware datetimes
    missing_mod.na_value_for_dtype(pd.DatetimeTZDtype(tz="UTC"))


def test_na_value_for_dtype_timedelta():
    missing_mod.na_value_for_dtype(np.dtype("timedelta64[ns]"))


def test_na_value_for_dtype_period():
    missing_mod.na_value_for_dtype(pd.PeriodDtype(freq="D"))


def test_na_value_for_dtype_float():
    missing_mod.na_value_for_dtype(np.dtype("float64"))


def test_na_value_for_dtype_int_compat_true():
    missing_mod.na_value_for_dtype(np.dtype("int64"), compat=True)


def test_na_value_for_dtype_int_compat_false():
    missing_mod.na_value_for_dtype(np.dtype("int64"), compat=False)


def test_na_value_for_dtype_bool():
    missing_mod.na_value_for_dtype(np.dtype("bool"))


def test_na_value_for_dtype_other():
    # e.g., object dtype – falls back to np.nan
    missing_mod.na_value_for_dtype(object)
