import pandas as pd
import numpy as np
import pytest

# Test interpolate with axis=0 (default behavior)
def test_interpolate_axis_0():
    # Simple DataFrame with numeric values and a missing value
    df = pd.DataFrame({"a": [1, np.nan, 3], "b": [4, 5, 6]})
    # Call interpolate; should return a DataFrame without raising
    result = df.interpolate(axis=0)
    # Access result to ensure computation is performed
    _ = result.iloc[0, 0]

# Test interpolate with axis=1 (column-wise interpolation)
def test_interpolate_axis_1():
    df = pd.DataFrame({"a": [1, 2, 3], "b": [np.nan, 5, 6]})
    result = df.interpolate(axis=1)
    _ = result.iloc[0, 1]

# Test interpolate with an invalid axis value to trigger the new else branch
def test_interpolate_invalid_axis():
    df = pd.DataFrame({"a": [1, 2, 3]})
    # Axis value that is neither 0 nor 1; the current implementation
    # is expected to raise an exception (e.g., UnboundLocalError) because
    # the variable `ax` is not defined in this branch.
    with pytest.raises(Exception):
        df.interpolate(axis=2)
