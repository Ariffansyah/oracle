import pytest
import pandas as pd
import numpy as np


def test_loc_multiindex_series_key():
    # MultiIndex with a Series key (1‑D) should be converted to a list and then handled
    idx = pd.MultiIndex.from_product([['a', 'b'], [1, 2]], names=['letter', 'number'])
    df = pd.DataFrame({'value': [10, 20, 30, 40]}, index=idx)
    key = pd.Series([('a', 1), ('b', 2)])
    result = df.loc[key]
    # The result should be a DataFrame (selection succeeds) and not raise
    assert isinstance(result, pd.DataFrame)


def test_loc_multiindex_dataframe_key_not_implemented():
    # Passing a DataFrame as a key for a MultiIndex should raise NotImplementedError
    idx = pd.MultiIndex.from_product([['a', 'b'], [1, 2]])
    df = pd.DataFrame({'value': [10, 20, 30, 40]}, index=idx)
    key = pd.DataFrame([('a', 1), ('b', 2)])
    with pytest.raises(NotImplementedError):
        _ = df.loc[key]


def test_loc_multiindex_multidim_key_not_implemented():
    # Passing a multidimensional ndarray as a key for a MultiIndex should raise NotImplementedError
    idx = pd.MultiIndex.from_product([['a', 'b'], [1, 2]])
    df = pd.DataFrame({'value': [10, 20, 30, 40]}, index=idx)
    key = np.array([[('a', 1), ('b', 2)], [('a', 2), ('b', 1)]])
    with pytest.raises(NotImplementedError):
        _ = df.loc[key]


def test_loc_simple_list_key():
    # Normal list‑like indexing on a non‑MultiIndex path (unchanged behaviour)
    df = pd.DataFrame({'value': [10, 20, 30]}, index=['x', 'y', 'z'])
    result = df.loc[['x', 'z']]
    assert list(result.index) == ['x', 'z']


def test_iloc_slice():
    df = pd.DataFrame({'a': [1, 2, 3]})
    result = df.iloc[1:3]
    assert list(result['a']) == [2, 3]


def test_iloc_list_key():
    df = pd.DataFrame({'a': [1, 2, 3]})
    result = df.iloc[[0, 2]]
    assert list(result['a']) == [1, 3]


def test_iloc_bool_indexer():
    df = pd.DataFrame({'a': [1, 2, 3]})
    mask = [True, False, True]
    result = df.iloc[mask]
    assert list(result['a']) == [1, 3]


def test_iloc_non_integer_key_type_error():
    df = pd.DataFrame({'a': [1, 2, 3]})
    with pytest.raises(TypeError):
        _ = df.iloc['a']
