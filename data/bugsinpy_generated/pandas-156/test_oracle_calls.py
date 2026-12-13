import pandas as pd
import numpy as np
import pytest
from pandas.core.sparse.frame import SparseDataFrame


def test_combine_match_index_basic():
    # Create two SparseDataFrames with matching columns and index
    df1 = pd.DataFrame({"A": [1, 2], "B": [3, 4]}, dtype="float")
    df2 = pd.DataFrame({"A": [10, 20], "B": [30, 40]}, dtype="float")
    sdf1 = SparseDataFrame(df1)
    sdf2 = SparseDataFrame(df2)

    # Function that adds the underlying numpy arrays element‑wise
    def add_arrays(a, b):
        return a + b

    result = sdf1._combine_match_index(sdf2, add_arrays)
    # Expected values are element‑wise sums
    expected = pd.DataFrame({"A": [11, 22], "B": [33, 44]}, dtype="float")
    pd.testing.assert_frame_equal(result.sparse.to_dense(), expected)


def test_combine_match_index_level_error():
    df1 = pd.DataFrame({"A": [1]}, dtype="float")
    df2 = pd.DataFrame({"A": [2]}, dtype="float")
    sdf1 = SparseDataFrame(df1)
    sdf2 = SparseDataFrame(df2)

    def dummy_func(a, b):
        return a

    with pytest.raises(NotImplementedError):
        sdf1._combine_match_index(sdf2, dummy_func, level="foo")


def test_combine_match_columns_basic():
    # Left SparseDataFrame with a single column and integer index
    left_df = pd.DataFrame({"A": [5]}, index=[0])
    left_sdf = SparseDataFrame(left_df)

    # Right SparseDataFrame: index matches left's column name, single column "A"
    right_df = pd.DataFrame({"A": [2]}, index=["A"])
    right_sdf = SparseDataFrame(right_df)

    # Function that adds the series value (first element) to the float
    def series_plus_float(series, val):
        return series.iloc[0] + val

    result = left_sdf._combine_match_columns(right_sdf, series_plus_float)
    # Expected result: 5 (from left) + 2.0 (float of right) = 7
    expected = pd.DataFrame({"A": [7]}, index=[0])
    pd.testing.assert_frame_equal(result.sparse.to_dense(), expected)


def test_combine_match_columns_level_error():
    left_df = pd.DataFrame({"A": [1]}, index=[0])
    right_df = pd.DataFrame({"A": [2]}, index=["A"])
    left_sdf = SparseDataFrame(left_df)
    right_sdf = SparseDataFrame(right_df)

    def dummy_func(series, val):
        return series

    with pytest.raises(NotImplementedError):
        left_sdf._combine_match_columns(right_sdf, dummy_func, level="bar")
