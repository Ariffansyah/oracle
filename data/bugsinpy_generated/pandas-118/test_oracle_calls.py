import pytest
import pandas as pd
import numpy as np
from pandas.core.reshape.melt import melt

def test_melt_missing_id_vars_raises_keyerror():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    with pytest.raises(KeyError):
        melt(df, id_vars=["C"])

def test_melt_missing_value_vars_raises_keyerror():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    with pytest.raises(KeyError):
        melt(df, value_vars=["C"])

def test_melt_single_id_var_converted_to_list():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    result = melt(df, id_vars="A", value_vars="B")
    assert isinstance(result, pd.DataFrame)

def test_melt_multiple_value_vars():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4], "C": [5, 6]})
    result = melt(df, id_vars=["A"], value_vars=["B", "C"])
    assert isinstance(result, pd.DataFrame)
    expected_cols = ["A", "variable", "value"]
    assert list(result.columns) == expected_cols

def test_melt_multiindex_columns():
    cols = pd.MultiIndex.from_tuples([("X", "A"), ("X", "B")])
    df = pd.DataFrame([[1, 2], [3, 4]], columns=cols)
    result = melt(df, id_vars=[("X", "A")], value_vars=[("X", "B")])
    assert isinstance(result, pd.DataFrame)
    assert list(result.columns) == [("X", "A"), "variable", "value"]
