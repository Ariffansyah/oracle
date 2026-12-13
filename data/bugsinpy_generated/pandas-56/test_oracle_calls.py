import pandas as pd
import pytest


def test_get_value_takeable_true_datetime():
    # DataFrame with a datetime column to trigger maybe_box_datetimelike handling
    df = pd.DataFrame({"date": pd.date_range("2020-01-01", periods=3)})
    # Access the first element using takeable=True, which should go through the new branch
    result = df._get_value(0, "date", takeable=True)
    # The call itself is the recording; no assertion needed
    _ = result


def test_get_value_takeable_true_non_datetime():
    # DataFrame with a simple integer column
    df = pd.DataFrame({"num": [10, 20, 30]})
    # Access the second element using takeable=True
    result = df._get_value(1, "num", takeable=True)
    _ = result


def test_get_value_takeable_false():
    # DataFrame with mixed types
    df = pd.DataFrame({"a": [1, 2, 3], "b": ["x", "y", "z"]})
    # Access using the default path (takeable=False)
    result = df._get_value(2, "b")
    _ = result
