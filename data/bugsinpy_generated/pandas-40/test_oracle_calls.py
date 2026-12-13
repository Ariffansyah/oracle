import pandas as pd
import numpy as np
from pandas.core.reshape.merge import _get_join_indexers, _factorize_keys

def test_get_join_indexers_inner():
    left_keys = [pd.Series([1, 2, 3]), pd.Series(["a", "b", "c"])]
    right_keys = [pd.Series([1, 2, 4]), pd.Series(["a", "b", "d"])]
    # default sort=True, how="inner"
    _get_join_indexers(left_keys, right_keys, sort=True, how="inner")

def test_get_join_indexers_left_no_sort():
    left_keys = [pd.Series([1, 2, 3])]
    right_keys = [pd.Series([1, 2, 4])]
    # sort=False, how="left" should add sort flag to kwargs internally
    _get_join_indexers(left_keys, right_keys, sort=False, how="left", dummy=0)

def test_factorize_keys_categorical_equal():
    cat1 = pd.Categorical(["x", "y", "x"], categories=["x", "y"])
    cat2 = pd.Categorical(["x", "y", "y"], categories=["x", "y"])
    _factorize_keys(cat1, cat2, sort=False)

def test_factorize_keys_categorical_mismatch():
    cat1 = pd.Categorical(["x", "y"], categories=["x", "y"])
    cat2 = pd.Categorical(["y", "x"], categories=["y", "x"])
    _factorize_keys(cat1, cat2, sort=False)

def test_factorize_keys_datetime_tz():
    dt1 = pd.Series(pd.date_range("2021-01-01", periods=3, tz="UTC"))
    dt2 = pd.Series(pd.date_range("2021-01-01", periods=3, tz="UTC"))
    _factorize_keys(dt1, dt2, sort=False)

def test_factorize_keys_integer():
    arr1 = np.array([1, 2, 3], dtype=np.int64)
    arr2 = np.array([1, 2, 4], dtype=np.int64)
    _factorize_keys(arr1, arr2, sort=False)

def test_factorize_keys_extension_array():
    ext1 = pd.array([1, 2, None], dtype="Int64")
    ext2 = pd.array([1, 2, 3], dtype="Int64")
    _factorize_keys(ext1, ext2, sort=False)
