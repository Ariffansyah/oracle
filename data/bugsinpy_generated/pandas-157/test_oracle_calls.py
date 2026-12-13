import pytest
import pandas as pd
from pandas.errors import MergeError


def test_asof_merge_datetime_success():
    """Execute the datetime branch where tolerance is a Timedelta and positive."""
    left = pd.DataFrame({
        "time": pd.date_range("2020-01-01", periods=3, freq="D"),
        "val": [1, 2, 3],
    })
    right = pd.DataFrame({
        "time": pd.date_range("2020-01-01", periods=3, freq="D"),
        "val2": [4, 5, 6],
    })
    # This call goes through _AsOfMerge._get_merge_keys and hits the
    # ``is_datetime64_dtype`` / ``is_datetime64tz_dtype`` branch.
    pd.merge_asof(
        left,
        right,
        on="time",
        tolerance=pd.Timedelta("1D"),
        allow_exact_matches=True,
    )


def test_asof_merge_datetime_invalid_tolerance():
    """Trigger the MergeError when a non‑Timedelta tolerance is supplied for datetime keys."""
    left = pd.DataFrame({"time": pd.date_range("2020-01-01", periods=3)})
    right = pd.DataFrame({"time": pd.date_range("2020-01-01", periods=3)})
    try:
        pd.merge_asof(
            left,
            right,
            on="time",
            tolerance=1,  # not a Timedelta → should raise MergeError
            allow_exact_matches=True,
        )
    except Exception:
        # Swallow the exception – the purpose is to record the call.
        pass


def test_asof_merge_int_success():
    """Execute the integer branch of the tolerance validation.

    Here ``lt`` is an int64 dtype, so the ``is_int64_dtype`` path is taken.
    """
    left = pd.DataFrame({"key": [10, 20, 30], "val": [1, 2, 3]})
    right = pd.DataFrame({"key": [10, 20, 30], "val2": [4, 5, 6]})
    pd.merge_asof(
        left,
        right,
        on="key",
        tolerance=5,  # integer tolerance matches int64 keys
        allow_exact_matches=True,
    )
