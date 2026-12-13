import pandas as pd
import pytest

# Tests for NDFrame._iget_item_cache

def test_iget_item_cache_unique_axis():
    # DataFrame with unique column names (default)
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    # item refers to positional indexer; 0 should retrieve the first column cache
    result = df._iget_item_cache(0)
    # Ensure the call completes without error; result is a Series
    assert isinstance(result, pd.Series)


def test_iget_item_cache_nonunique_axis():
    # DataFrame with duplicate column names makes the info axis non‑unique
    df = pd.DataFrame([[1, 2], [3, 4]], columns=["a", "a"])
    # The method should fall back to _take_with_is_copy and return a Series
    result = df._iget_item_cache(0)
    assert isinstance(result, pd.Series)

# Tests for _iLocIndexer._is_scalar_access

def test_iloc_is_scalar_access_len_mismatch():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    # iloc expects a tuple with length equal to ndim (2 for DataFrame)
    # Providing a shorter tuple should return False
    flag = df.iloc._is_scalar_access((0,))
    assert flag is False


def test_iloc_is_scalar_access_non_integer_key():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    # Non‑integer key should cause the method to return False
    flag = df.iloc._is_scalar_access(("a", 0))
    assert flag is False


def test_iloc_is_scalar_access_non_unique_axis():
    # Duplicate column names make the column axis non‑unique
    df = pd.DataFrame([[1, 2], [3, 4]], columns=["a", "a"])
    # Even though keys are integers, the non‑unique axis forces False
    flag = df.iloc._is_scalar_access((0, 0))
    assert flag is False


def test_iloc_is_scalar_access_true_path():
    df = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    # All conditions satisfied: length matches ndim, keys are integers, axis is unique
    flag = df.iloc._is_scalar_access((0, 0))
    assert flag is True
