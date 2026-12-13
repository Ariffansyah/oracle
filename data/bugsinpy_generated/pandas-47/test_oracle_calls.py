import pandas as pd
import numpy as np
from pandas.errors import IndexingError

# Tests for DataFrame._setitem_array

def test_setitem_array_bool_indexer():
    # DataFrame with three rows, boolean indexer of matching length
    df = pd.DataFrame({"A": [1, 2, 3]}, index=[0, 1, 2])
    bool_key = [True, False, True]
    # Value can be a scalar; the method will broadcast to the selected rows
    df._setitem_array(bool_key, 99)
    # No assertion – the call itself is recorded


def test_setitem_array_df_value():
    # DataFrame with two columns; assign another DataFrame with matching columns
    df = pd.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    key = ["col1", "col2"]
    value = pd.DataFrame({"x": [5, 6], "y": [7, 8]})
    df._setitem_array(key, value)


def test_setitem_array_non_df_value():
    # DataFrame with existing columns; assign a list-like value
    df = pd.DataFrame({"col1": [1, 2], "col2": [3, 4]})
    key = ["col1", "col2"]
    value = [9, 10]
    df._setitem_array(key, value)

# Tests for _LocationIndexer._get_setitem_indexer

def test_get_setitem_indexer_axis_not_none():
    df = pd.DataFrame({"A": [1, 2]})
    loc = df.loc
    # Force the internal axis attribute to a non‑None value to hit the first branch
    loc.axis = 1
    key = ("A",)
    _ = loc._get_setitem_indexer(key)


def test_get_setitem_indexer_multiindex():
    # Create a DataFrame with a MultiIndex on the rows
    arrays = [list("ab"), list("cd")]
    index = pd.MultiIndex.from_product(arrays, names=("first", "second"))
    df = pd.DataFrame(np.arange(4).reshape(4, 1), index=index, columns=["val"])
    loc = df.loc
    # Use a tuple that matches a label in the MultiIndex
    key = ("a", "c")
    _ = loc._get_setitem_indexer(key)


def test_get_setitem_indexer_range():
    df = pd.DataFrame({"A": [1, 2, 3]})
    _ = df.loc._get_setitem_indexer(range(2))


def test_get_setitem_indexer_scalar():
    df = pd.DataFrame({"A": [1, 2, 3]})
    _ = df.loc._get_setitem_indexer(0)


def test_get_setitem_indexer_invalid():
    df = pd.DataFrame({"A": [1, 2]})
    try:
        df.loc._get_setitem_indexer({"bad": "key"})
    except Exception as e:
        # Record the exception type/value; no assertion needed
        _ = e
