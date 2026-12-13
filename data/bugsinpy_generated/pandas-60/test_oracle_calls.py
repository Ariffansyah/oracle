import pytest
import numpy as np
import pandas as pd
import pandas.testing as pdt


def _simple_sum(x):
    """Helper function that works for both raw ndarray and pandas Series."""
    return np.sum(x)


def test_rolling_apply_raw_false():
    # Rolling with window=2, raw=False (default)
    ser = pd.Series([1, 2, 3, 4])
    rol = ser.rolling(window=2)
    result = rol.apply(_simple_sum, raw=False)
    expected = pd.Series([np.nan, 3, 5, 7])
    pdt.assert_series_equal(result, expected)


def test_rolling_apply_raw_true():
    # Rolling with window=2, raw=True – function receives a numpy array
    ser = pd.Series([1, 2, 3, 4])
    rol = ser.rolling(window=2)
    result = rol.apply(_simple_sum, raw=True)
    expected = pd.Series([np.nan, 3, 5, 7])
    pdt.assert_series_equal(result, expected)


def test_rolling_apply_invalid_raw_type():
    ser = pd.Series([1, 2, 3])
    rol = ser.rolling(window=2)
    with pytest.raises(ValueError, match="raw parameter must be `True` or `False`"):
        rol.apply(_simple_sum, raw="not_bool")


def test_rolling_apply_cython_engine_with_kwargs():
    ser = pd.Series([1, 2, 3])
    rol = ser.rolling(window=2)
    # Providing engine_kwargs for the cython engine should raise a ValueError
    with pytest.raises(ValueError, match="cython engine does not accept engine_kwargs"):
        rol.apply(_simple_sum, engine="cython", engine_kwargs={"foo": "bar"})
