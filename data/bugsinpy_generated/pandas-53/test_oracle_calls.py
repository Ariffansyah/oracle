import pytest
import pandas as pd
from pandas.core.indexes.base import Index
from pandas.core.series import Series


def test_index_convert_scalar_indexer_loc_integer_invalid():
    # Index with object dtype does not hold integer values
    idx = pd.Index(["a", "b", "c"])  # dtype object
    # Ensure holds_integer is False
    assert not idx.holds_integer()
    # Expect an exception when converting integer key with kind='loc'
    with pytest.raises(Exception):
        idx._convert_scalar_indexer(1, kind="loc")


def test_index_convert_scalar_indexer_loc_integer_valid():
    # Index with integer dtype holds integer values
    idx = pd.Index([1, 2, 3])  # dtype int64
    assert idx.holds_integer()
    # Should return the key unchanged without raising
    result = idx._convert_scalar_indexer(1, kind="loc")
    assert result == 1


def test_series_get_value_takeable():
    # Series with default integer index
    s = pd.Series([10, 20, 30])
    # takeable=True should bypass index lookup and use the underlying array
    value = s._get_value(1, takeable=True)
    assert value == 20


def test_series_get_value_not_takeable():
    # Series with default integer index
    s = pd.Series([10, 20, 30])
    # takeable=False should delegate to index.get_value
    value = s._get_value(1, takeable=False)
    assert value == 20
