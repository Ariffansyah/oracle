import pandas as pd
import numpy as np
import operator

# Tests for NDFrame.__invert__ (invoked via the ~ operator)

def test_ndframe_invert_empty():
    """Calling invert on an empty DataFrame should return the same object."""
    empty_df = pd.DataFrame()
    # The operation should hit the ``if not self.size`` branch.
    result = ~empty_df
    # No assertions – the test harness records the call and its result.


def test_ndframe_invert_nonempty():
    """Calling invert on a non‑empty integer DataFrame exercises the new path."""
    df = pd.DataFrame([[1, 2], [3, 4]], dtype=np.int64)
    # This triggers the ``operator.inv`` branch.
    result = ~df

# Tests for pandas.core.indexing.check_bool_indexer

def test_check_bool_indexer_sparse():
    """Sparse boolean indexer should be converted to dense via ``to_dense``."""
    from pandas.core.indexing import check_bool_indexer
    idx = pd.Index([0, 1, 2])
    # SparseArray is recognised as sparse; ``to_dense`` is exercised.
    key = pd.arrays.SparseArray([True, False, True])
    result = check_bool_indexer(idx, key)


def test_check_bool_indexer_series_match():
    """Series with matching index should bypass reindexing logic."""
    from pandas.core.indexing import check_bool_indexer
    idx = pd.Index([0, 1, 2])
    key = pd.Series([True, False, True], index=idx)
    result = check_bool_indexer(idx, key)


def test_check_bool_indexer_series_mismatch():
    """Series with a non‑matching index triggers the reindexing path and raises.
    The exception is allowed to propagate so the harness records it.
    """
    from pandas.core.indexing import check_bool_indexer
    idx = pd.Index([0, 1, 2])
    # Index differs from ``idx``; this should raise ``IndexingError``.
    key = pd.Series([True, False, True], index=[0, 2, 3])
    result = check_bool_indexer(idx, key)
