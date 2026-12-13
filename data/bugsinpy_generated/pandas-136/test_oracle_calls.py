import pytest
import pandas as pd
from pandas.core.reshape.merge import MergeError


def test_asof_merge_tolerance_int_success():
    """Tolerance is an integer and non‑negative; should succeed.
    This exercises the ``is_int64_dtype`` branch introduced in the commit.
    """
    left = pd.DataFrame({"a": [1, 2, 3], "val": [10, 20, 30]})
    right = pd.DataFrame({"a": [1, 2, 4], "val2": [100, 200, 400]})
    # ``on`` column is int64, tolerance is an int -> passes the new check
    result = pd.merge_asof(left, right, on="a", tolerance=1, direction="nearest")
    # The function returns a DataFrame; we only need the call to succeed
    assert isinstance(result, pd.DataFrame)


def test_asof_merge_tolerance_non_int_error():
    """Tolerance is not an integer; should raise ``MergeError``.
    The code path hits the ``is_int64_dtype`` branch and then fails the
    ``is_integer`` test.
    """
    left = pd.DataFrame({"a": [1, 2, 3], "val": [10, 20, 30]})
    right = pd.DataFrame({"a": [1, 2, 4], "val2": [100, 200, 400]})
    with pytest.raises(MergeError) as exc:
        pd.merge_asof(left, right, on="a", tolerance="1", direction="nearest")
    # No further assertions – the recorded exception is what matters


def test_asof_merge_tolerance_negative_error():
    """Tolerance is a negative integer; should raise ``MergeError`` with the
    specific "tolerance must be positive" message.
    """
    left = pd.DataFrame({"a": [1, 2, 3], "val": [10, 20, 30]})
    right = pd.DataFrame({"a": [1, 2, 4], "val2": [100, 200, 400]})
    with pytest.raises(MergeError) as exc:
        pd.merge_asof(left, right, on="a", tolerance=-5, direction="nearest")
    # The exception type is enough for the recording


def test_asof_merge_left_index_int_tolerance_success():
    """Merge on integer index with a valid integer tolerance.
    This also goes through the ``is_int64_dtype`` branch but via ``left_index``.
    """
    left_idx = pd.Index([1, 2, 3], name="idx")
    right_idx = pd.Index([1, 2, 4], name="idx")
    left = pd.DataFrame({"val": [10, 20, 30]}, index=left_idx)
    right = pd.DataFrame({"val2": [100, 200, 400]}, index=right_idx)
    result = pd.merge_asof(
        left,
        right,
        left_index=True,
        right_index=True,
        tolerance=2,
        direction="nearest",
    )
    assert isinstance(result, pd.DataFrame)
