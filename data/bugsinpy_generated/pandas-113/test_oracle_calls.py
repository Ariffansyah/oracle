import pytest
import numpy as np
import pandas as pd


def test_cmp_integerarray_with_integerarray():
    """Compare two IntegerArray objects, exercising mask handling and the
    new direct ``op(self._data, other)`` path."""
    arr1 = pd.array([1, 2, None], dtype="Int64")
    arr2 = pd.array([1, None, 3], dtype="Int64")
    # Equality comparison
    _ = arr1 == arr2
    # Inequality comparison
    _ = arr1 != arr2


def test_cmp_integerarray_with_list():
    """Compare an IntegerArray with a list-like object of matching length."""
    arr = pd.array([1, 2, 3], dtype="Int64")
    other = [1, 2, 4]
    _ = arr == other
    _ = arr != other


def test_cmp_integerarray_with_2d_array():
    """Pass a 2‑dimensional ndarray to trigger the NotImplementedError branch."""
    arr = pd.array([1, 2, 3], dtype="Int64")
    other = np.array([[1, 2, 3], [4, 5, 6]])
    with pytest.raises(NotImplementedError):
        _ = arr == other


def test_cmp_integerarray_length_mismatch():
    """Provide a list-like of different length to raise a ValueError."""
    arr = pd.array([1, 2, 3], dtype="Int64")
    other = [1, 2]
    with pytest.raises(ValueError):
        _ = arr == other


def test_cmp_integerarray_with_scalar():
    """Compare an IntegerArray with a scalar, exercising the simple ``op`` call."""
    arr = pd.array([1, 2, 3], dtype="Int64")
    _ = arr == 2
    _ = arr != 2
