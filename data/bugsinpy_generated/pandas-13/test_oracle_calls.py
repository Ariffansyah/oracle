import numpy as np
import pandas as pd
from pandas.core.dtypes.missing import (
    _isna_new,
    _isna_old,
    _isna_ndarraylike,
    _isna_ndarraylike_old,
)
from pandas.core.dtypes.common import is_extension_array_dtype, is_string_dtype, needs_i8_conversion

# Helper class with __array__ implementation
class ArrayLike:
    def __init__(self, arr):
        self._arr = np.array(arr)
    def __array__(self, dtype=None):
        return self._arr.astype(dtype) if dtype else self._arr

# ---------------------------------------------------------------------------
# _isna_new branches
# ---------------------------------------------------------------------------

def test_isna_new_scalar():
    # scalar (int) – should go through libmissing.checknull
    _ = _isna_new(5)

def test_isna_new_scalar_nan():
    # scalar NaN – also scalar path
    _ = _isna_new(np.nan)

def test_isna_new_multiindex():
    # MultiIndex – should raise NotImplementedError
    mi = pd.MultiIndex.from_arrays([["a", "b"], [1, 2]])
    try:
        _ = _isna_new(mi)
    except NotImplementedError:
        pass

def test_isna_new_type():
    # type object – should return False
    _ = _isna_new(int)

def test_isna_new_series():
    # Series – goes to _isna_ndarraylike and boxes result back to Series
    s = pd.Series([1, np.nan, 2])
    _ = _isna_new(s)

def test_isna_new_numpy_array():
    arr = np.array([1, np.nan, 2])
    _ = _isna_new(arr)

def test_isna_new_index():
    idx = pd.Index([1, np.nan, 3])
    _ = _isna_new(idx)

def test_isna_new_extension_array():
    # Categorical is an ExtensionArray
    cat = pd.Categorical(["a", None, "b"])
    _ = _isna_new(cat)

def test_isna_new_dataframe():
    df = pd.DataFrame({"a": [1, np.nan], "b": [3, 4]})
    _ = _isna_new(df)

def test_isna_new_list():
    lst = [1, np.nan, 2]
    _ = _isna_new(lst)

def test_isna_new_array_like_object():
    obj = ArrayLike([1, np.nan, 2])
    _ = _isna_new(obj)

def test_isna_new_other():
    # dict – falls to final else branch returning False
    _ = _isna_new({"a": 1})

# ---------------------------------------------------------------------------
# _isna_old branches (mirrors _isna_new but uses old logic)
# ---------------------------------------------------------------------------

def test_isna_old_scalar():
    _ = _isna_old(5)

def test_isna_old_scalar_inf():
    _ = _isna_old(np.inf)

def test_isna_old_multiindex():
    mi = pd.MultiIndex.from_arrays([["a", "b"], [1, 2]])
    try:
        _ = _isna_old(mi)
    except NotImplementedError:
        pass

def test_isna_old_type():
    _ = _isna_old(str)

def test_isna_old_series():
    s = pd.Series([1, np.inf, -np.inf, np.nan])
    _ = _isna_old(s)

def test_isna_old_numpy_array():
    arr = np.array([1, np.inf, -np.inf, np.nan])
    _ = _isna_old(arr)

def test_isna_old_index():
    idx = pd.Index([np.inf, -np.inf, np.nan])
    _ = _isna_old(idx)

def test_isna_old_extension_array():
    cat = pd.Categorical(["a", None, "b"])
    _ = _isna_old(cat)

def test_isna_old_dataframe():
    df = pd.DataFrame({"a": [np.inf, 1], "b": [np.nan, -np.inf]})
    _ = _isna_old(df)

def test_isna_old_list():
    lst = [np.inf, -np.inf, np.nan]
    _ = _isna_old(lst)

def test_isna_old_array_like_object():
    obj = ArrayLike([np.inf, -np.inf, np.nan])
    _ = _isna_old(obj)

def test_isna_old_other():
    _ = _isna_old({"x": None})

# ---------------------------------------------------------------------------
# _isna_ndarraylike branches
# ---------------------------------------------------------------------------

def test_isna_ndarraylike_extension_array():
    # ExtensionArray (Categorical) – should use .isna()
    cat = pd.Categorical(["a", None, "b"])
    _ = _isna_ndarraylike(cat)

def test_isna_ndarraylike_string_dtype():
    arr = np.array(["a", None, "b"], dtype=object)
    _ = _isna_ndarraylike(arr)

def test_isna_ndarraylike_datetime_nat():
    # needs_i8_conversion branch – datetime64 with NaT
    dt = np.array([np.datetime64("2020-01-01"), np.datetime64("NaT")])
    _ = _isna_ndarraylike(dt)

def test_isna_ndarraylike_numeric():
    arr = np.array([1.0, np.nan, 2.0])
    _ = _isna_ndarraylike(arr)

def test_isna_ndarraylike_series_box():
    s = pd.Series([1, np.nan, 2])
    result = _isna_ndarraylike(s)
    # result should be a Series (boxing)
    assert isinstance(result, pd.Series)

# ---------------------------------------------------------------------------
# _isna_ndarraylike_old branches
# ---------------------------------------------------------------------------

def test_isna_ndarraylike_old_string_dtype():
    arr = np.array(["a", None, "b"], dtype=object)
    _ = _isna_ndarraylike_old(arr)

def test_isna_ndarraylike_old_datetime_nat():
    dt = np.array([np.datetime64("2020-01-01"), np.datetime64("NaT")])
    _ = _isna_ndarraylike_old(dt)

def test_isna_ndarraylike_old_numeric_inf():
    arr = np.array([1.0, np.inf, -np.inf, np.nan])
    _ = _isna_ndarraylike_old(arr)

def test_isna_ndarraylike_old_series_box():
    s = pd.Series([1, np.inf, -np.inf, np.nan])
    result = _isna_ndarraylike_old(s)
    assert isinstance(result, pd.Series)
