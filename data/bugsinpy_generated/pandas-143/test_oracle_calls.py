import numpy as np
import pandas as pd


def test_get_indexer_early_return_method():
    ri = pd.RangeIndex(0, 5)
    # method is not None, should trigger early return to super().get_indexer
    _ = ri.get_indexer([0, 1], method='pad')


def test_get_indexer_early_return_not_list_like():
    ri = pd.RangeIndex(0, 5)
    # target is not list‑like (int), should trigger early return
    _ = ri.get_indexer(5)


def test_get_indexer_positive_step():
    ri = pd.RangeIndex(0, 10, 2)
    target = [0, 2, 3, 8, 10]
    # method and tolerance are None, target is list‑like → main logic
    _ = ri.get_indexer(target)


def test_get_indexer_negative_step():
    ri = pd.RangeIndex(10, 0, -2)
    target = [10, 8, 6, 5, 0]
    # reversed range handling
    _ = ri.get_indexer(target)


def test_get_indexer_non_integer_dtype():
    ri = pd.RangeIndex(0, 5)
    target = np.array([0.0, 1.5])
    # non‑integer dtype should fall back to super().get_indexer
    _ = ri.get_indexer(target)


def test_get_indexer_with_limit():
    ri = pd.RangeIndex(0, 10, 2)
    target = [0, 2, 4]
    # limit is provided but not part of the early‑return condition
    _ = ri.get_indexer(target, limit=3)
