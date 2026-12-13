import pandas as pd
import pytest
from pandas.core.reshape.merge import _MergeOperation, _AsOfMerge


def test_merge_operation_uses_index_values():
    # left_on is empty, right_on is non‑empty, left index is a simple RangeIndex
    left = pd.DataFrame({"a": [1, 2, 3]})
    right = pd.DataFrame({"b": [1, 2, 3]})

    # Instantiate the internal _MergeOperation directly
    op = _MergeOperation(
        left,
        right,
        how="inner",
        on=None,
        left_on=None,
        right_on=["b"],
        left_index=False,
        right_index=False,
        sort=False,
        suffixes=("_x", "_y"),
        copy=True,
        indicator=False,
        validate=None,
    )

    # Call the method that was changed; the result is recorded by the test harness
    left_keys, right_keys, join_names = op._get_merge_keys()
    # No assertions – the test runner records arguments, return values and exceptions


def test_asof_merge_get_merge_keys_path():
    # Build minimal DataFrames suitable for an asof merge
    left = pd.DataFrame({"time": [1, 2, 3], "val": [10, 20, 30]})
    right = pd.DataFrame({"time": [1, 2, 3], "val2": [100, 200, 300]})

    # Bypass the complex __init__ by creating an uninitialised instance and setting attributes manually
    asof_op = object.__new__(_AsOfMerge)
    asof_op.left = left
    asof_op.right = right
    asof_op.left_on = []          # no explicit left keys
    asof_op.right_on = []         # no explicit right keys
    asof_op.left_index = False
    asof_op.right_index = False
    asof_op.tolerance = None
    asof_op.allow_exact_matches = True

    # The method under test calls the parent implementation and then performs validation
    left_keys, right_keys, join_names = asof_op._get_merge_keys()
    # No assertions – the test harness records the call details
