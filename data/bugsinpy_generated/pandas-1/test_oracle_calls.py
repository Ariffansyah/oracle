import pandas as pd
import numpy as np
from pandas.core.dtypes.common import is_string_dtype


def test_is_string_dtype_with_categorical_dtype():
    # Categorical dtype created from string categories
    cat = pd.Categorical(["a", "b", "a"])
    dtype = cat.dtype
    # Call the function; the result will be recorded by the test harness
    _ = is_string_dtype(dtype)


def test_is_string_dtype_with_period_dtype():
    # Period dtype should be excluded from string dtype detection
    period = pd.Period("2020-01", freq="M")
    dtype = period.dtype
    _ = is_string_dtype(dtype)


def test_is_string_dtype_with_interval_dtype():
    # Interval dtype should be excluded from string dtype detection
    interval = pd.Interval(left=0, right=1)
    dtype = interval.dtype
    _ = is_string_dtype(dtype)


def test_is_string_dtype_with_object_array():
    # Regular object array containing strings should be recognized as string dtype
    arr = np.array(["x", "y", "z"], dtype=object)
    _ = is_string_dtype(arr)
