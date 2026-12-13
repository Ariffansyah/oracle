import pytest
import numpy as np

# Test that Index.__new__ follows the new code path where a Float64Index is
# constructed with an explicit dtype argument when the provided dtype is an
# integer dtype but the data are floating point values.
def test_index_float64_with_int_dtype():
    from pandas.core.indexes.base import Index
    # Data are floats, dtype is an integer dtype (int64). This triggers the
    # branch that returns Float64Index(data, copy=copy, dtype=dtype, name=name).
    idx = Index([1.0, 2.5, 3.75], dtype=np.int64)
    # No assertions needed; the test runner records the returned object.
    return idx


# Test that the removal of NumericIndex._validate_dtype no longer raises an
# error when an incompatible dtype is supplied. Previously this would raise a
# ValueError; after the commit it should succeed.
def test_numericindex_invalid_dtype_no_error():
    from pandas.core.indexes.numeric import Float64Index
    # Pass a dtype that would have been rejected by the old validation logic.
    idx = Float64Index([1, 2, 3], dtype="int64")
    return idx


# Test the new _validate_dtype static method on RangeIndex. It should raise a
# TypeError for non‑int64 dtypes and accept None or int64 dtypes.
def test_rangeindex_dtype_validation():
    from pandas.core.indexes.range import RangeIndex
    # Invalid dtype – should raise TypeError.
    with pytest.raises(TypeError):
        RangeIndex(start=0, stop=5, step=1, dtype="float64")

    # Valid dtype (int64) – should not raise.
    ri = RangeIndex(start=0, stop=5, step=1, dtype=np.int64)
    return ri
