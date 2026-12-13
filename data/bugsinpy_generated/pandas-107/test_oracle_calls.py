import pandas as pd
import pytest


def test_append_series_without_name_ignore_index_true():
    # DataFrame with a single column
    df = pd.DataFrame({"A": [1, 2]})
    # Series without a name
    s = pd.Series([3], name=None)
    # ignore_index=True should allow appending without a name
    result = df.append(s, ignore_index=True)
    # Access result to ensure the code path executed
    _ = result.shape


def test_append_series_without_name_ignore_index_false_raises():
    df = pd.DataFrame({"A": [1, 2]})
    s = pd.Series([3], name=None)
    with pytest.raises(TypeError):
        df.append(s, ignore_index=False)


def test_append_series_with_name():
    df = pd.DataFrame({"A": [1, 2]})
    # Series with a name; index name of df is None by default
    s = pd.Series([3], name="row1")
    result = df.append(s, ignore_index=False)
    # The new row should be accessible via the series name as index label
    _ = result.loc["row1"]


def test_append_series_extra_column():
    # Original DataFrame has columns A and B
    df = pd.DataFrame({"A": [1, 2], "B": [10, 20]})
    # Series has an extra column C and a name
    s = pd.Series([3, 30], index=["A", "C"], name="newrow")
    result = df.append(s, ignore_index=False)
    # Result should have column C (with NaN for original rows) and a row labeled 'newrow'
    _ = result["C"]
    _ = result.loc["newrow"]
