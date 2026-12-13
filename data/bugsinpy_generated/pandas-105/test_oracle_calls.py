import pandas as pd
import pytest

# Test DataFrame.transpose with default arguments (no positional or keyword args)
def test_dataframe_transpose_default():
    # Homogeneous dtype DataFrame
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    # Call the method; any return value or exception will be recorded by the test harness
    result = df.transpose()
    # Access a property to ensure the result is materialised (e.g., values)
    _ = result.values

# Test DataFrame.transpose with a copy flag (should trigger the copy branch in NDFrame.transpose)
def test_dataframe_transpose_copy_flag():
    df = pd.DataFrame({"x": [True, False], "y": [1.5, 2.5]})
    # The copy flag is accepted via **kwargs; the underlying implementation may copy the data
    result = df.transpose(copy=True)
    _ = result.values

# Test DataFrame.transpose with extra unexpected keyword (should be ignored in the new version,
# but may raise in the old version – the harness will record the difference)
def test_dataframe_transpose_extra_kwargs():
    df = pd.DataFrame({"col": ["a", "b"]})
    # Pass an arbitrary kwarg that has no effect in the new implementation
    result = df.transpose(foo="bar")
    _ = result.values

# Test DataFrame.transpose with duplicate axes to hit the validation error in NDFrame.transpose
def test_dataframe_transpose_duplicate_axes():
    df = pd.DataFrame({"p": [1, 2], "q": [3, 4]})
    # This should raise a ValueError because axes are not unique
    df.transpose(0, 0)

# Test Series.transpose (inherits NDFrame.transpose) with copy flag
def test_series_transpose_copy_flag():
    s = pd.Series([10, 20, 30])
    result = s.transpose(copy=True)
    _ = result.values

# Test Series.transpose with an unexpected keyword argument (new version accepts, old may error)
def test_series_transpose_extra_kwargs():
    s = pd.Series(["x", "y"])
    result = s.transpose(extra="value")
    _ = result.values
