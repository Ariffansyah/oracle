import pandas as pd
import pytest


def test_get_indexer_non_unique_categorical():
    # self index can be any Index; target is a CategoricalIndex to trigger the is_categorical branch
    self_idx = pd.Index([1, 2, 3])
    target = pd.CategoricalIndex([2, 4])
    # Call the method; we only need to ensure the branch is exercised
    self_idx.get_indexer_non_unique(target)


def test_get_indexer_non_unique_all_dates():
    # Both self and target are DatetimeIndex; self.is_all_dates is True, triggering the second branch
    self_idx = pd.date_range(start='2020-01-01', periods=3, freq='D')
    target = pd.date_range(start='2020-01-02', periods=2, freq='D')
    self_idx.get_indexer_non_unique(target)


def test_get_indexer_non_unique_default():
    # Neither categorical nor all‑dates; falls through to the else branch
    self_idx = pd.Index(['a', 'b', 'c'])
    target = pd.Index(['b', 'd'])
    self_idx.get_indexer_non_unique(target)
