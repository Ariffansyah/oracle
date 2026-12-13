import pytest
import numpy as np
import pandas as pd
from pandas.core.arrays.integer import IntegerArray

@pytest.fixture(scope="function")
def int_array():
    # Create an IntegerArray with a missing value
    return pd.array([1, None, 3], dtype="Int64")

def test_astype_fastpath_integer_dtype(int_array):
    # Use an explicit IntegerDtype instance to trigger the fastpath
    dtype = pd.Int64Dtype()
    result = int_array.astype(dtype)
    # Should return an IntegerArray (same class) without copying data
    assert isinstance(result, IntegerArray)
    # Underlying numpy data should match original data
    np.testing.assert_array_equal(result._data, int_array._data)
    # Masks should be identical
    assert result._mask.tolist() == int_array._mask.tolist()

def test_astype_to_float_dtype(int_array):
    # Casting to a float dtype should produce a NumPy ndarray with NaNs for missing values
    result = int_array.astype(np.float64)
    assert isinstance(result, np.ndarray)
    assert result.dtype == np.float64
    # Original values become floats, missing becomes np.nan
    expected = np.array([1.0, np.nan, 3.0], dtype=np.float64)
    np.testing.assert_array_equal(result, expected)

def test_astype_boolean_dtype_raises(int_array):
    # After the commit, BooleanDtype is no longer specially handled and should raise
    with pytest.raises(TypeError):
        int_array.astype(pd.BooleanDtype())
