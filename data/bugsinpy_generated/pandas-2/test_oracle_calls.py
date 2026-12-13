import pandas as pd
import pytest
from pandas.core import indexing as idx


def test_location_indexer_setitem_callable_key():
    # Use a callable key that returns a column label
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    # The callable receives the DataFrame and returns the column name
    key_callable = lambda obj: "A"
    # Setting via .loc should invoke com.apply_if_callable
    df.loc[key_callable] = [10, 20]
    assert df["A"].tolist() == [10, 20]


def test_scalar_access_indexer_setitem_valid_series():
    # .at on a Series uses _AtIndexer which implements _convert_key
    s = pd.Series([0, 1, 2], index=["x", "y", "z"])
    # Set a scalar value using .at (scalar access)
    s.at["y"] = 99
    assert s.at["y"] == 99


def test_scalar_access_indexer_setitem_invalid_key_length():
    # DataFrame with ndim=2; using .at with a key of wrong length should raise
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    with pytest.raises(ValueError, match="Not enough indexers for scalar access"):
        # key tuple length 1 instead of 2 for a DataFrame
        df.at[("A",)] = 5


def test_at_indexer_convert_key_setter_returns_list():
    df = pd.DataFrame({"A": [1]})
    at_indexer = df.at
    key = ("A", "A")
    # is_setter=True should return a list version of the key
    result = at_indexer._convert_key(key, is_setter=True)
    assert isinstance(result, list)
    assert result == list(key)


def test_at_indexer_setitem_fallback_to_loc_with_duplicate_columns():
    # Create a DataFrame with duplicate column names to make axes non‑unique
    df = pd.DataFrame([[1, 2], [3, 4]], columns=["A", "A"], index=[0, 1])
    # Ensure the axes are indeed not unique
    assert not df.columns.is_unique
    # Use .at to set a value; this should fall back to .loc internally
    df.at[0, "A"] = 99
    # The first occurrence of column "A" should be updated
    assert df.loc[0, "A"] == 99


def test_at_indexer_setitem_invalid_non_scalar_key():
    df = pd.DataFrame([[1, 2]], columns=["A", "B"], index=[0])
    # Provide a non‑scalar (list) inside the key tuple
    with pytest.raises(ValueError, match="Invalid call for scalar access"):
        df.at[(0, ["A"])] = 5


def test_iat_indexer_convert_key_integer_success_and_failure():
    df = pd.DataFrame([[10, 20], [30, 40]], columns=["A", "B"], index=[0, 1])
    # Successful integer indexing
    df.iat[0, 1] = 99
    assert df.iat[0, 1] == 99
    # Failure when a non‑integer is used
    with pytest.raises(ValueError, match="iAt based indexing can only have integer indexers"):
        # Attempt to use a string as a column indexer
        df.iat[0, "A"] = 5
