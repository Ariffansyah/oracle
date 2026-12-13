import pandas as pd
import numpy as np


def test_seriesgroupby_nunique_dropna_true():
    # Series with NaN values, grouping by another column
    df = pd.DataFrame({
        "key": ["a", "a", "b", "b"],
        "val": [1, np.nan, 1, 2],
    })
    ser = df["val"]
    # default dropna=True
    result = ser.groupby(df["key"]).nunique()
    # result is a Series; we just exercise the code path
    _ = result.tolist()


def test_seriesgroupby_nunique_dropna_false():
    df = pd.DataFrame({
        "key": ["a", "a", "b", "b"],
        "val": [1, np.nan, 1, 2],
    })
    ser = df["val"]
    result = ser.groupby(df["key"]).nunique(dropna=False)
    _ = result.tolist()


def test_seriesgroupby_count():
    df = pd.DataFrame({
        "key": ["x", "x", "y", "y", "y"],
        "val": [10, np.nan, 20, np.nan, 30],
    })
    ser = df["val"]
    result = ser.groupby(df["key"]).count()
    _ = result.tolist()


def test_dataframegroupby_count():
    df = pd.DataFrame({
        "grp": ["g1", "g1", "g2", "g2", "g2"],
        "a": [1, np.nan, 3, 4, np.nan],
        "b": [np.nan, 2, 3, np.nan, 5],
    })
    result = df.groupby("grp").count()
    _ = result.values


def test_dataframegroupby_nunique_dropna_true():
    df = pd.DataFrame({
        "grp": ["g1", "g1", "g2", "g2", "g2"],
        "a": [1, 1, 3, 3, np.nan],
        "b": [np.nan, 2, 2, 2, 5],
    })
    result = df.groupby("grp").nunique()
    _ = result.values


def test_dataframegroupby_nunique_dropna_false():
    df = pd.DataFrame({
        "grp": ["g1", "g1", "g2", "g2", "g2"],
        "a": [1, 1, 3, 3, np.nan],
        "b": [np.nan, 2, 2, 2, 5],
    })
    result = df.groupby("grp").nunique(dropna=False)
    _ = result.values


def test_groupby_size_series():
    ser = pd.Series([10, 20, 10, 30], index=["a", "a", "b", "b"])
    result = ser.groupby(ser.index).size()
    _ = result.tolist()


def test_groupby_size_dataframe():
    df = pd.DataFrame({
        "key": ["x", "x", "y", "y", "y"],
        "val": [1, 2, 3, 4, 5],
    })
    result = df.groupby("key").size()
    _ = result.tolist()


def test_groupby_nth_int():
    df = pd.DataFrame({
        "A": [1, 1, 2, 1, 2],
        "B": [np.nan, 2, 3, 4, 5],
    })
    result = df.groupby("A").nth(0)
    _ = result.values


def test_groupby_nth_list_and_dropna():
    df = pd.DataFrame({
        "A": [1, 1, 2, 1, 2],
        "B": [np.nan, 2, 3, 4, 5],
    })
    result = df.groupby("A").nth([0, 1], dropna="any")
    _ = result.values
