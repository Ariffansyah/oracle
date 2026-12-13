import pandas as pd
import numpy as np
import pytest
from pandas.core.ops import dispatch_to_series


def test_dispatch_to_series_timedelta_series_columns():
    """Test the branch where ``right`` is a Series with ``timedelta64[ns]`` dtype
    and ``axis='columns'``. The commit removed the special handling for this
    dtype, so the function should still execute without error and return a
    DataFrame equal to ``left`` when the supplied ``func`` simply returns the
    left column.
    """
    # Left DataFrame with two columns
    left = pd.DataFrame({"A": [1, 2], "B": [3, 4]})

    # Right Series whose index matches the columns of ``left`` and has
    # ``timedelta64[ns]`` dtype.
    right = pd.Series(
        [pd.Timedelta(days=1), pd.Timedelta(days=2)],
        index=left.columns,
        dtype="timedelta64[ns]",
    )

    # ``func`` ignores the right operand and returns the left operand unchanged.
    result = dispatch_to_series(left, right, lambda a, b: a, axis="columns")

    # The result should be a DataFrame identical to ``left``.
    assert isinstance(result, pd.DataFrame)
    pd.testing.assert_frame_equal(result, left)


def test_dispatch_to_series_non_timedelta_series_columns():
    """Test the same code path with a Series that does **not** have the
    ``timedelta64[ns]`` dtype. After the commit both cases share the same
    implementation, so the outcome should be identical to the previous test.
    """
    left = pd.DataFrame({"A": [5, 6], "B": [7, 8]})

    # Right Series with integer dtype.
    right = pd.Series([10, 20], index=left.columns)

    result = dispatch_to_series(left, right, lambda a, b: a, axis="columns")

    assert isinstance(result, pd.DataFrame)
    pd.testing.assert_frame_equal(result, left)
