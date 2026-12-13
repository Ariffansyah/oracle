import pandas as pd
import numpy as np
import pytest


def test_quantile_empty_numeric_default():
    """Call DataFrame.quantile on a frame with no numeric columns.
    This exercised the removed branch that handled ``len(data.columns) == 0``.
    """
    df = pd.DataFrame({
        "date": [pd.Timestamp("2020-01-01"), pd.Timestamp("2020-01-02")],
        "td": [pd.Timedelta(days=1), pd.Timedelta(days=2)],
    })
    # numeric_only defaults to True, so after _get_numeric_data() the frame has 0 columns
    result = df.quantile(0.5)
    # No assertions – the test runner records the return value or exception
    _ = result


def test_quantile_empty_numeric_axis1():
    """Call quantile with ``axis=1`` on a frame that becomes empty after numeric filtering.
    This also triggers the transposition logic.
    """
    df = pd.DataFrame({
        "date": [pd.Timestamp("2021-03-01"), pd.Timestamp("2021-03-02")],
        "td": [pd.Timedelta(days=3), pd.Timedelta(days=4)],
    })
    # axis=1 forces a transpose; numeric_only=True still yields no numeric columns
    result = df.quantile(0.5, axis=1)
    _ = result


def test_quantile_normal_numeric():
    """Call quantile on a normal numeric DataFrame to exercise the regular path.
    This ensures the function still works when columns are present.
    """
    data = np.arange(12).reshape(3, 4)
    df = pd.DataFrame(data, columns=["A", "B", "C", "D"])
    # Use a list of quantiles to get a DataFrame result
    result = df.quantile([0.25, 0.75], axis=0)
    _ = result


def test_quantile_normal_transposed():
    """Call quantile with ``axis=1`` on a normal numeric DataFrame.
    This tests the transposition branch when data is not empty.
    """
    data = np.arange(12).reshape(4, 3)
    df = pd.DataFrame(data, columns=["X", "Y", "Z"])
    result = df.quantile(0.5, axis=1)
    _ = result
