import pandas as pd
from pandas.core.reshape.pivot import pivot_table


def test_pivot_table_index_empty():
    # DataFrame with two grouping columns and a value column
    df = pd.DataFrame(
        {
            "A": ["x", "x", "y", "y"],
            "B": [1, 2, 1, 2],
            "C": [10, 20, 30, 40],
        }
    )
    # index is empty, columns has two keys -> resulting table.index will have nlevels > 1
    result = pivot_table(
        data=df,
        values="C",
        index=[],
        columns=["A", "B"],
        aggfunc="sum",
    )
    # No assertions; the call itself records the behavior.
    # Ensure the result is a DataFrame to avoid silent failures.
    assert isinstance(result, pd.DataFrame)


def test_pivot_table_index_nonempty():
    # Similar DataFrame but with a non‑empty index argument
    df = pd.DataFrame(
        {
            "A": ["x", "x", "y", "y"],
            "B": [1, 2, 1, 2],
            "C": [5, 15, 25, 35],
        }
    )
    # index has one column, columns has another -> still MultiIndex with nlevels > 1
    result = pivot_table(
        data=df,
        values="C",
        index=["A"],
        columns=["B"],
        aggfunc="sum",
    )
    assert isinstance(result, pd.DataFrame)
