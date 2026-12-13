import pytest
import numpy as np
import pandas as pd
from pandas.core.indexes.interval import IntervalIndex
from pandas.errors import InvalidIndexError


def test_get_indexer_overlapping_raises():
    # Overlapping intervals should raise InvalidIndexError regardless of target
    idx = IntervalIndex.from_tuples([(0, 2), (1, 3)])  # overlapping
    target = IntervalIndex.from_tuples([(0, 2), (2, 4)])
    with pytest.raises(InvalidIndexError):
        idx.get_indexer(target)


def test_get_indexer_equal_returns_range():
    idx = IntervalIndex.from_tuples([(0, 1), (1, 2), (2, 3)])
    result = idx.get_indexer(idx)
    expected = np.arange(len(idx), dtype="intp")
    assert np.array_equal(result, expected)


def test_get_indexer_different_closed_returns_minus_one():
    # left-closed vs right-closed intervals are incompatible
    left_closed = IntervalIndex.from_tuples([(0, 1), (1, 2)], closed="left")
    right_closed = IntervalIndex.from_tuples([(0, 1), (1, 2)], closed="right")
    result = left_closed.get_indexer(right_closed)
    expected = np.repeat(np.intp(-1), len(right_closed))
    assert np.array_equal(result, expected)


def test_get_indexer_non_overlapping_exact_match():
    idx = IntervalIndex.from_tuples([(0, 1), (2, 3), (4, 5)])
    target = IntervalIndex.from_tuples([(2, 3), (0, 1)])
    result = idx.get_indexer(target)
    # Expected positions: 2nd interval (index 1) then 1st interval (index 0)
    expected = np.array([1, 0], dtype="intp")
    assert np.array_equal(result, expected)


def test_get_indexer_scalar_homogeneous():
    # Scalar numeric target should be handled by IntervalTree
    idx = IntervalIndex.from_tuples([(0, 10), (10, 20), (20, 30)])
    target = [5, 15, 25, 35]  # last value falls outside any interval
    result = idx.get_indexer(target)
    expected = np.array([0, 1, 2, -1], dtype="intp")
    assert np.array_equal(result, expected)


def test_get_indexer_heterogeneous_scalar_mixed():
    idx = IntervalIndex.from_tuples([(0, 10), (10, 20)])
    target = [5, "not-a-number", 15]
    result = idx.get_indexer(target)
    # "not-a-number" should raise KeyError inside get_loc and become -1
    expected = np.array([0, -1, 1], dtype="intp")
    assert np.array_equal(result, expected)


def test_get_indexer_categorical_target():
    # After the commit, categorical targets are processed via the scalar branch
    idx = IntervalIndex.from_tuples([(0, 1), (1, 2), (2, 3)])
    cat_intervals = pd.Categorical(IntervalIndex.from_tuples([(0, 1), (2, 3)]))
    result = idx.get_indexer(cat_intervals)
    # Expected: first interval matches index 0, second matches index 2, others -1
    expected = np.array([0, 2], dtype="intp")
    assert np.array_equal(result, expected)
