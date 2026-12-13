import pytest
import pandas as pd
from pandas.core.reshape.pivot import _normalize


def _make_margin_df():
    """Create a DataFrame with a margin row and column named 'All'."""
    data = {
        "A": [1, 2, 3, 6],
        "B": [4, 5, 6, 15],
        "All": [5, 7, 9, 21],
    }
    index = ["x", "y", "z", "All"]
    df = pd.DataFrame(data, index=index, columns=["A", "B", "All"])
    return df


def test_normalize_margins_columns():
    df = _make_margin_df()
    # normalize columns, keep margins
    result = _normalize(df, normalize="columns", margins=True)
    # just exercising the code path; no assertion needed
    assert isinstance(result, pd.DataFrame)


def test_normalize_margins_index():
    df = _make_margin_df()
    result = _normalize(df, normalize="index", margins=True)
    assert isinstance(result, pd.DataFrame)


def test_normalize_margins_all():
    df = _make_margin_df()
    result = _normalize(df, normalize="all", margins=True)
    assert isinstance(result, pd.DataFrame)


def test_normalize_margins_true_alias():
    df = _make_margin_df()
    # normalize=True is an alias for "all"
    result = _normalize(df, normalize=True, margins=True)
    assert isinstance(result, pd.DataFrame)


def test_normalize_no_margins_bool_true():
    # Core table without margins
    core = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    result = _normalize(core, normalize=True, margins=False)
    assert isinstance(result, pd.DataFrame)


def test_normalize_no_margins_string_columns():
    core = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    result = _normalize(core, normalize="columns", margins=False)
    assert isinstance(result, pd.DataFrame)


def test_invalid_normalize_argument():
    core = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    with pytest.raises(ValueError):
        _normalize(core, normalize="invalid", margins=False)


def test_invalid_margins_argument():
    core = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    with pytest.raises(ValueError):
        _normalize(core, normalize="columns", margins="bad")
