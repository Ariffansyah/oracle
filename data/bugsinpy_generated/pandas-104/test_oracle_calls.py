import pandas as pd
import numpy as np
import pytest


def test_quantile_multiple_q_numeric():
    # DataFrame with two groups and numeric values
    df = pd.DataFrame({
        "key": ["a", "a", "a", "b", "b", "b"],
        "val": [1, 2, 3, 1, 3, 5],
    })
    # Call quantile with a list of quantiles to trigger the else‑branch
    result = df.groupby("key")["val"].quantile([0.25, 0.5, 0.75])
    # Access the result to ensure the computation is performed
    _ = result.head()


def test_quantile_multiple_q_integer_dtype():
    # Integer dtype values; should go through the same path
    df = pd.DataFrame({
        "key": ["x", "x", "y", "y", "y"],
        "val": [10, 20, 30, 40, 50],
    })
    result = df.groupby("key")["val"].quantile([0.0, 0.5, 1.0])
    _ = result.head()


def test_quantile_multiple_q_datetime_dtype():
    # Datetime64 dtype values; quantile works after conversion to float internally
    dates = pd.date_range("2020-01-01", periods=6, freq="D")
    df = pd.DataFrame({
        "key": ["a", "a", "b", "b", "b", "b"],
        "val": dates,
    })
    result = df.groupby("key")["val"].quantile([0.33, 0.66])
    _ = result.head()


def test_quantile_object_dtype_raises():
    # Object dtype (strings) should raise a TypeError inside quantile
    df = pd.DataFrame({
        "key": ["a", "a", "b", "b"],
        "val": ["foo", "bar", "baz", "qux"],
    })
    with pytest.raises(TypeError):
        df.groupby("key")["val"].quantile([0.5])
