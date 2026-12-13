import pandas as pd
from pandas.core.strings import StringMethods


def test_get_series_list_with_index_returns_series_using_its_own_index():
    # Original object can be a Series; its index is irrelevant for this branch
    orig_series = pd.Series(["a", "b"], index=[0, 1])
    sm = StringMethods(orig_series)

    # "others" is an Index, which should trigger the changed branch
    others_index = pd.Index(["x", "y"], name="myidx")

    result = sm._get_series_list(others_index)

    # The function should return a list with a single Series
    assert isinstance(result, list) and len(result) == 1
    ser = result[0]
    # The Series should contain the values of the Index
    assert isinstance(ser, pd.Series)
    assert ser.tolist() == list(others_index)
    # Crucially, the Series must use the Index itself as its index (the change)
    assert ser.index.equals(others_index)


def test_get_series_list_with_series_returns_original_series():
    # When "others" is already a Series, the method should simply wrap it
    orig_series = pd.Series(["foo", "bar"], index=[10, 20])
    sm = StringMethods(orig_series)

    other_series = pd.Series(["x", "y"], index=[30, 40])
    result = sm._get_series_list(other_series)

    assert isinstance(result, list) and len(result) == 1
    assert result[0] is other_series
