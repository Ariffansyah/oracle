import pandas as pd
import pytest
from pandas.core.indexing import _LocIndexer, _iLocIndexer, convert_to_index_sliceable
from pandas.core.indexes.multi import MultiIndex
from pandas.core.common import is_scalar, is_integer

# Helper dummy object for indexers
class DummyObj:
    def __init__(self, axes):
        self.axes = axes
        self.ndim = len(axes)

# ---------------------------------------------------------------------------
# Tests for _LocIndexer._is_scalar_access
# ---------------------------------------------------------------------------

def test_loc_is_scalar_access_len_mismatch():
    # ndim = 1, but key length 2 -> should be False
    obj = DummyObj([pd.Index([1, 2, 3])])
    loc = _LocIndexer(obj)
    assert loc._is_scalar_access((1, 2)) is False


def test_loc_is_scalar_access_non_scalar():
    # key element is a list, not a scalar -> False
    obj = DummyObj([pd.Index([1, 2, 3])])
    loc = _LocIndexer(obj)
    assert loc._is_scalar_access(([1, 2],)) is False


def test_loc_is_scalar_access_multiindex_axis():
    # axis is a MultiIndex -> should be False even if scalar
    mi = MultiIndex.from_product([["a", "b"], [1, 2]])
    obj = DummyObj([mi])
    loc = _LocIndexer(obj)
    assert loc._is_scalar_access(("a",)) is False


def test_loc_is_scalar_access_non_unique_axis():
    # Index with duplicate values -> not unique -> False
    idx = pd.Index([1, 1, 2])
    obj = DummyObj([idx])
    loc = _LocIndexer(obj)
    assert loc._is_scalar_access((1,)) is False


def test_loc_is_scalar_access_true_path():
    # Unique Index, scalar key, correct length -> True
    idx = pd.Index([10, 20, 30])
    obj = DummyObj([idx])
    loc = _LocIndexer(obj)
    assert loc._is_scalar_access((20,)) is True

# ---------------------------------------------------------------------------
# Tests for _LocIndexer._get_partial_string_timestamp_match_key
# ---------------------------------------------------------------------------

def test_loc_get_partial_string_key_single_string():
    # MultiIndex with first level a DatetimeIndex (is_all_dates=True)
    dates = pd.date_range("2020-01-01", periods=3)
    letters = pd.Index(["A", "B"])
    mi = MultiIndex.from_product([dates, letters])
    loc = _LocIndexer(DummyObj([mi]))
    result = loc._get_partial_string_timestamp_match_key("2020-01-01", mi)
    # Expect a tuple: (string, slice(None), ...)
    assert isinstance(result, tuple)
    assert result[0] == "2020-01-01"
    assert all(isinstance(s, slice) for s in result[1:])


def test_loc_get_partial_string_key_tuple_components():
    dates = pd.date_range("2021-01-01", periods=2)
    letters = pd.Index(["X", "Y"])
    mi = MultiIndex.from_product([dates, letters])
    loc = _LocIndexer(DummyObj([mi]))
    key = ("2021-01-01", "X")
    result = loc._get_partial_string_timestamp_match_key(key, mi)
    # First component should become a slice, second stays unchanged
    assert isinstance(result, tuple)
    assert isinstance(result[0], slice)
    assert result[0].start == "2021-01-01"
    assert result[0].stop == "2021-01-01"
    assert result[1] == "X"


def test_loc_get_partial_string_key_no_multiindex():
    # When labels is not a MultiIndex, key should be returned unchanged
    idx = pd.Index([1, 2, 3])
    loc = _LocIndexer(DummyObj([idx]))
    key = "some_string"
    result = loc._get_partial_string_timestamp_match_key(key, idx)
    assert result == key

# ---------------------------------------------------------------------------
# Tests for _iLocIndexer._is_scalar_access
# ---------------------------------------------------------------------------

def test_iloc_is_scalar_access_len_mismatch():
    obj = DummyObj([pd.Index([0, 1, 2])])
    iloc = _iLocIndexer(obj)
    assert iloc._is_scalar_access((0, 1)) is False


def test_iloc_is_scalar_access_non_integer():
    obj = DummyObj([pd.Index([0, 1, 2])])
    iloc = _iLocIndexer(obj)
    assert iloc._is_scalar_access((1.5,)) is False


def test_iloc_is_scalar_access_non_unique_axis():
    idx = pd.Index([0, 0, 1])
    obj = DummyObj([idx])
    iloc = _iLocIndexer(obj)
    assert iloc._is_scalar_access((0,)) is False


def test_iloc_is_scalar_access_true_path():
    idx = pd.Index([5, 6, 7])
    obj = DummyObj([idx])
    iloc = _iLocIndexer(obj)
    assert iloc._is_scalar_access((6,)) is True

# ---------------------------------------------------------------------------
# Tests for convert_to_index_sliceable
# ---------------------------------------------------------------------------

def test_convert_slice_returns_sliceable():
    df = pd.DataFrame({"a": [1, 2, 3]}, index=pd.Index([10, 20, 30]))
    sl = slice(10, 20)
    result = convert_to_index_sliceable(df, sl)
    # The result should be a slice object produced by the index engine
    assert isinstance(result, slice)


def test_convert_str_key_is_column_returns_none():
    df = pd.DataFrame({"col": [1, 2, 3]})
    result = convert_to_index_sliceable(df, "col")
    assert result is None


def test_convert_str_partial_date_returns_slice():
    # DataFrame with a DatetimeIndex (is_all_dates == True)
    dates = pd.date_range("2022-01-01", periods=5, freq="D")
    df = pd.DataFrame({"val": range(5)}, index=dates)
    # Use a date string that matches the index
    result = convert_to_index_sliceable(df, "2022-01-03")
    # Should return a slice (or a slice-like object) rather than None
    assert isinstance(result, slice)


def test_convert_str_non_date_returns_none():
    df = pd.DataFrame({"val": [1, 2, 3]}, index=pd.Index([1, 2, 3]))
    result = convert_to_index_sliceable(df, "not_a_date")
    assert result is None

# ---------------------------------------------------------------------------
# Test that abstract _LocationIndexer._is_scalar_access raises NotImplementedError
# ---------------------------------------------------------------------------

def test_location_indexer_abstract_method_raises():
    from pandas.core.indexing import _LocationIndexer
    class Dummy(_LocationIndexer):
        def __init__(self):
            pass
    dummy = Dummy()
    with pytest.raises(NotImplementedError):
        dummy._is_scalar_access((1,))
