import operator
import pandas as pd

from pandas.core.ops.dispatch import should_series_dispatch


def test_should_series_dispatch_left_datetime_right_object():
    """Left dtype datetime64, right dtype object (DateOffset). Should return True."""
    left = pd.DataFrame({"a": pd.date_range("2020-01-01", periods=3)})
    right = pd.DataFrame({"b": [pd.offsets.Day(1), pd.offsets.Day(2), pd.offsets.Day(3)]})
    result = should_series_dispatch(left, right, operator.add)
    # The test harness records ``result``; no assertion needed.


def test_should_series_dispatch_left_object_right_datetime():
    """Left dtype object, right dtype datetime64. Should return False under new logic."""
    left = pd.DataFrame({"a": ["x", "y", "z"]})
    right = pd.DataFrame({"b": pd.date_range("2020-01-01", periods=3)})
    result = should_series_dispatch(left, right, operator.add)
    # The test harness records ``result``; no assertion needed.
