import pandas as pd
import pytest

# Tests for SeriesGroupBy.pct_change

def test_series_groupby_pct_change_default():
    # Simple numeric series grouped by a categorical key
    s = pd.Series([1, 2, 4, 8], index=["a", "a", "b", "b"])
    grp = s.groupby(s.index)
    # Call pct_change with default parameters
    result = grp.pct_change()
    # Result should be a Series with same index
    assert isinstance(result, pd.Series)
    assert result.index.equals(s.index)


def test_series_groupby_pct_change_freq():
    # Series with datetime index to exercise the freq branch
    dates = pd.date_range("2021-01-01", periods=4, freq="D")
    s = pd.Series([10, 20, 30, 40], index=dates)
    grp = s.groupby([0, 0, 1, 1])  # arbitrary grouping
    # freq is truthy, should take the early return path
    result = grp.pct_change(freq="D")
    assert isinstance(result, pd.Series)
    # The result should be identical to pandas' own pct_change on the series
    expected = s.pct_change(freq="D")
    pd.testing.assert_series_equal(result, expected)


def test_series_groupby_pct_change_fill_method_none():
    # When fill_method is None, the removed block would have set it to "pad".
    # After the commit, getattr(self, None) raises AttributeError.
    s = pd.Series([1, 2, 3, 4])
    grp = s.groupby([0, 0, 1, 1])
    with pytest.raises(AttributeError):
        grp.pct_change(fill_method=None)

# Tests for DataFrameGroupBy.pct_change

def test_groupby_pct_change_default():
    df = pd.DataFrame({"A": [1, 2, 3, 4], "B": [10, 20, 30, 40]})
    grp = df.groupby([0, 0, 1, 1])
    result = grp.pct_change()
    assert isinstance(result, pd.DataFrame)
    assert result.shape == df.shape


def test_groupby_pct_change_freq():
    # DataFrame with datetime index to trigger freq branch
    dates = pd.date_range("2021-01-01", periods=4, freq="D")
    df = pd.DataFrame({"A": [10, 20, 30, 40]}, index=dates)
    grp = df.groupby([0, 0, 1, 1])
    result = grp.pct_change(freq="D")
    assert isinstance(result, pd.DataFrame)
    expected = df.pct_change(freq="D")
    pd.testing.assert_frame_equal(result, expected)


def test_groupby_pct_change_axis_not_zero():
    # axis != 0 forces the apply branch
    df = pd.DataFrame({"A": [1, 2, 3], "B": [4, 5, 6]})
    grp = df.groupby([0, 0, 1])
    result = grp.pct_change(axis=1)
    assert isinstance(result, pd.DataFrame)
    # For axis=1, pandas computes pct_change across columns per row
    expected = df.pct_change(axis=1)
    pd.testing.assert_frame_equal(result, expected)


def test_groupby_pct_change_fill_method_none():
    # After the commit, fill_method=None should raise AttributeError
    df = pd.DataFrame({"A": [1, 2, 3, 4]})
    grp = df.groupby([0, 0, 1, 1])
    with pytest.raises(AttributeError):
        grp.pct_change(fill_method=None)
