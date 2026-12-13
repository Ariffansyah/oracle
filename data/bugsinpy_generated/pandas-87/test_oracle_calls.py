import numpy as np
import pandas as pd
from pandas.core.reshape.pivot import crosstab


def test_crosstab_basic_dummy_column():
    # Simple case with no values, should add __dummy__ column internally
    index = np.array(["foo", "foo", "bar", "bar", "foo"])  # row factor
    columns = np.array(["one", "two", "one", "two", "one"])  # column factor
    # Call crosstab; this will exercise the path where values is None
    result = crosstab(index, columns)
    # Ensure result is a DataFrame and has expected shape (2 rows x 2 cols)
    assert isinstance(result, pd.DataFrame)
    assert result.shape == (2, 2)


def test_crosstab_with_values_and_aggfunc():
    # Provide explicit values and an aggregation function (sum)
    index = np.array(["a", "a", "b", "b", "a"])
    columns = np.array(["x", "y", "x", "y", "x"])
    values = np.array([1, 2, 3, 4, 5])
    # Use sum as aggfunc
    result = crosstab(index, columns, values=values, aggfunc=sum)
    assert isinstance(result, pd.DataFrame)
    # Verify that the aggregation happened (a-x should be 1+5=6, b-y should be 4, etc.)
    assert result.loc["a", "x"] == 6
    assert result.loc["b", "y"] == 4


def test_crosstab_normalize_all():
    # Test the post‑process normalize branch
    index = np.array(["cat", "cat", "dog", "dog"])
    columns = np.array(["red", "blue", "red", "blue"])
    result = crosstab(index, columns, normalize="all")
    assert isinstance(result, pd.DataFrame)
    # All values should sum to 1.0
    total = result.to_numpy().sum()
    assert np.isclose(total, 1.0)


def test_crosstab_with_margins():
    # Test margins=True to ensure the margins arguments are passed correctly
    index = np.array(["x", "x", "y", "y"])
    columns = np.array(["a", "b", "a", "b"])
    result = crosstab(index, columns, margins=True)
    assert isinstance(result, pd.DataFrame)
    # Margins add an extra row and column named "All"
    assert "All" in result.index
    assert "All" in result.columns
