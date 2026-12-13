import numpy as np
import pandas as pd
import pytest

# Tests for pandas.core.indexes.base.Index._shallow_copy_with_infer

def test_shallow_copy_with_infer_empty():
    # Create a simple Index
    idx = pd.Index([1, 2, 3])
    # Call with empty values and no dtype kwarg – should copy dtype from original
    new_idx = idx._shallow_copy_with_infer([], copy=False)
    assert isinstance(new_idx, pd.Index)
    # dtype should be the same as the original
    assert new_idx.dtype == idx.dtype


def test_shallow_copy_with_infer_nonempty():
    idx = pd.Index([1, 2, 3])
    # Provide non‑empty values; the branch that may use the subclass constructor
    new_idx = idx._shallow_copy_with_infer([4, 5, 6])
    assert isinstance(new_idx, pd.Index)
    # Values should match the supplied ones
    assert list(new_idx) == [4, 5, 6]

# Tests for pandas.core.indexes.base.Index.get_indexer_non_unique

def test_get_indexer_non_unique_categorical():
    # CategoricalIndex triggers the first branch (is_categorical)
    cat_idx = pd.CategoricalIndex(["a", "b", "c", "a"])
    target = pd.CategoricalIndex(["a", "c", "d"])
    indexer, missing = cat_idx.get_indexer_non_unique(target)
    # indexer should contain positions of matches (or -1 for no match)
    assert isinstance(indexer, np.ndarray)
    assert isinstance(missing, np.ndarray)
    # Verify that a known value is found
    assert indexer[0] == 0  # first "a" matches position 0 in cat_idx


def test_get_indexer_non_unique_all_dates():
    # Both self and target are DatetimeIndex – triggers the second branch
    dt_self = pd.DatetimeIndex(["2020-01-01", "2020-01-02", "2020-01-03"], tz="UTC")
    dt_target = pd.DatetimeIndex(["2020-01-02", "2020-01-04"], tz="UTC")
    indexer, missing = dt_self.get_indexer_non_unique(dt_target)
    assert isinstance(indexer, np.ndarray)
    # The first target date exists at position 1 in dt_self
    assert indexer[0] == 1
    # The second target date does not exist → -1
    assert indexer[1] == -1


def test_get_indexer_non_unique_default():
    # Fallback branch for generic Index objects
    idx = pd.Index(["x", "y", "z"])
    target = pd.Index(["y", "a"])
    indexer, missing = idx.get_indexer_non_unique(target)
    assert isinstance(indexer, np.ndarray)
    # "y" is at position 1, "a" is missing → -1
    assert indexer.tolist() == [1, -1]

# Tests for pandas.core.indexes.period.PeriodIndex.get_indexer_non_unique

def test_period_index_get_indexer_non_unique_same_freq():
    pi_self = pd.PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    pi_target = pd.PeriodIndex(["2020-02", "2020-04"], freq="M")
    indexer, missing = pi_self.get_indexer_non_unique(pi_target)
    # "2020-02" matches position 1, "2020-04" is missing → -1
    assert indexer.tolist() == [1, -1]
    assert missing.tolist() == [0, 1]


def test_period_index_get_indexer_non_unique_diff_freq():
    pi_self = pd.PeriodIndex(["2020-01", "2020-02"], freq="M")
    pi_target = pd.PeriodIndex(["2020-01", "2020-02"], freq="D")
    indexer, missing = pi_self.get_indexer_non_unique(pi_target)
    # Frequencies differ → all -1
    assert np.all(indexer == -1)
    assert np.all(missing == -1)


def test_period_index_get_indexer_non_unique_other_target():
    pi_self = pd.PeriodIndex(["2020-01", "2020-02"], freq="M")
    # Target is a generic Index (Int64Index) – should fall back to int64 engine
    target = pd.Index([0, 1])
    # The engine expects integer positions; here we just ensure the call succeeds
    indexer, missing = pi_self.get_indexer_non_unique(target)
    assert isinstance(indexer, np.ndarray)
    assert isinstance(missing, np.ndarray)
