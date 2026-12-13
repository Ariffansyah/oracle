import numpy as np
import pandas as pd
import pytest
from pandas.core.dtypes.missing import _isna_old


def test_isna_scalar_nan():
    assert _isna_old(np.nan) is True


def test_isna_scalar_none():
    assert _isna_old(None) is True


def test_isna_multiindex_raises():
    mi = pd.MultiIndex.from_product([['a', 'b'], [1, 2]])
    with pytest.raises(NotImplementedError):
        _isna_old(mi)


def test_isna_type_returns_false():
    assert _isna_old(int) is False
    assert _isna_old(str) is False


def test_isna_series():
    s = pd.Series([1, np.nan, None])
    result = _isna_old(s)
    assert isinstance(result, np.ndarray)
    # pandas treats None as NaN in object dtype, so both should be True
    assert result.tolist() == [False, True, True]


def test_isna_ndarray():
    arr = np.array([1, np.nan, 2])
    result = _isna_old(arr)
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [False, True, False]


def test_isna_index():
    idx = pd.Index([1, np.nan, 3])
    result = _isna_old(idx)
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [False, True, False]


def test_isna_extension_array():
    # IntegerArray is a pandas ExtensionArray (ABCExtensionArray)
    ext = pd.array([1, None, 3], dtype="Int64")
    result = _isna_old(ext)
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [False, True, False]


def test_isna_list():
    lst = [1, None, 3]
    result = _isna_old(lst)
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [False, True, False]


def test_isna_array_like_object():
    class MyArray:
        def __array__(self):
            return np.array([1, np.nan, 2])
    obj = MyArray()
    result = _isna_old(obj)
    assert isinstance(result, np.ndarray)
    assert result.tolist() == [False, True, False]


def test_isna_other_object():
    class Dummy:
        pass
    dummy = Dummy()
    result = _isna_old(dummy)
    assert result is False
