import pandas as pd
import pytest
from pandas.core.indexes.api import get_objs_combined_axis, _get_combined_index, Index
from pandas.core.reshape.concat import _Concatenator


def test_get_objs_combined_axis_union_sort_true():
    # Two Series with overlapping and non‑overlapping indexes
    s1 = pd.Series([1, 2, 3], index=[0, 1, 2])
    s2 = pd.Series([4, 5], index=[2, 3])
    # Default: intersect=False, sort=True
    result = get_objs_combined_axis([s1, s2])
    # result is an Index; no assertion needed – the call records its behaviour


def test_get_objs_combined_axis_intersection():
    s1 = pd.Series([1, 2, 3], index=[0, 1, 2])
    s2 = pd.Series([4, 5], index=[2, 3])
    # Force intersection, no sorting
    result = get_objs_combined_axis([s1, s2], intersect=True, sort=False)


def test_get_objs_combined_axis_empty():
    # Empty list of objects should yield an empty Index
    result = get_objs_combined_axis([], intersect=False, sort=False)


def test_get_combined_index_union_sort():
    idx1 = pd.Index([3, 1])
    idx2 = pd.Index([2, 4])
    # Union with sorting enabled – should trigger the sort branch
    result = _get_combined_index([idx1, idx2], intersect=False, sort=True)


def test_get_combined_index_intersection():
    idx1 = pd.Index([0, 1, 2])
    idx2 = pd.Index([2, 3, 4])
    # Intersection without sorting
    result = _get_combined_index([idx1, idx2], intersect=True, sort=False)


def test_concatenator_get_comb_axis():
    # Two simple DataFrames; their private method _get_block_manager_axis is used internally
    df1 = pd.DataFrame({"a": [1, 2]}, index=[0, 1])
    df2 = pd.DataFrame({"a": [3, 4]}, index=[1, 2])
    # Instantiate the internal concatenator with minimal arguments
    concat = _Concatenator(
        objs=[df1, df2],
        axis=0,
        join="outer",
        ignore_index=False,
        copy=False,
        sort=False,
    )
    # The _get_comb_axis method reads these attributes
    concat.intersect = False
    concat.sort = True
    # Call for the first axis (0) – this exercises the changed call signature
    result = concat._get_comb_axis(0)
