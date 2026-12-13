import numpy as np
import pytest
from pandas.core.arrays.integer import IntegerArray


def test_values_for_argsort_some_masked():
    # Data with a mix of masked and unmasked entries
    data = np.array([1, 2, 3], dtype="int64")
    mask = np.array([False, True, False])
    arr = IntegerArray(data, mask)
    # Call the method; the result is recorded by the test harness
    result = arr._values_for_argsort()
    # Ensure the call completes without error
    assert isinstance(result, np.ndarray)


def test_values_for_argsort_no_masked():
    # Data with no masked entries (mask all False)
    data = np.array([5, 6, 7], dtype="int64")
    mask = np.array([False, False, False])
    arr = IntegerArray(data, mask)
    result = arr._values_for_argsort()
    assert isinstance(result, np.ndarray)


def test_values_for_argsort_all_masked():
    # Data where every entry is masked
    data = np.array([10, 20], dtype="int64")
    mask = np.array([True, True])
    arr = IntegerArray(data, mask)
    result = arr._values_for_argsort()
    assert isinstance(result, np.ndarray)
