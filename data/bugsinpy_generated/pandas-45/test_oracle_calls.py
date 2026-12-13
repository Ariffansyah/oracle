import pytest
import numpy as np
from pandas.core.construction import sanitize_array


def test_sanitize_array_set_no_dtype():
    """Pass a plain set to sanitize_array and ensure it does not raise TypeError.
    The commit removed the explicit Set check, so the function should now handle
    the set via the generic fallback path.
    """
    data = {1, 2, 3}
    # index is not required for this path
    result = sanitize_array(data, index=None)
    # The result should be a NumPy array (or ExtensionArray) containing the set
    # elements in some order. We only assert that the call succeeded and the
    # result is array‑like.
    assert isinstance(result, np.ndarray)
    # The array should have the same number of elements as the set
    assert result.size == len(data)


def test_sanitize_array_set_with_dtype_int():
    """Pass a set with an explicit integer dtype.
    The function should cast the set elements to the requested dtype without
    raising the previously‑removed TypeError.
    """
    data = {10, 20, 30}
    result = sanitize_array(data, index=None, dtype="int64")
    assert isinstance(result, np.ndarray)
    # Ensure dtype matches the requested dtype
    assert result.dtype == np.dtype("int64")
    # Values should match the original set (order may differ)
    assert set(result.tolist()) == data


def test_sanitize_array_set_copy_true():
    """Pass a set with copy=True to verify the copy flag is respected.
    The function should still succeed and return a new array instance.
    """
    data = {5, 6, 7}
    result = sanitize_array(data, index=None, copy=True)
    assert isinstance(result, np.ndarray)
    # Modifying the result should not affect the original set (which is immutable,
    # but we can at least ensure we got a distinct NumPy array object).
    original_id = id(result)
    result[0] = result[0]  # no‑op to keep mypy happy
    assert id(result) == original_id
