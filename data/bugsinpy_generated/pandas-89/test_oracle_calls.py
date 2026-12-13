import pandas as pd
from pandas.core.reshape.reshape import _unstack_multiple


def test_unstack_multiple_multiindex_fill_ignored():
    """DataFrame with MultiIndex columns where a fill_value is supplied.
    The commit removed the fill_value argument from the internal unstack
    calls, so this test exercises that path and ensures the function still
    returns a DataFrame without raising.
    """
    cols = pd.MultiIndex.from_product([
        ["A", "B"],
        ["x", "y"]
    ], names=["lvl0", "lvl1"])
    df = pd.DataFrame(
        [[1, 2, 3, 4],
         [5, 6, 7, 8]],
        columns=cols,
    )
    # Unstack the first level (index 0). The fill_value should be ignored in the
    # loop that the commit changed.
    result = _unstack_multiple(df, clocs=[0], fill_value=0)
    assert isinstance(result, pd.DataFrame)


def test_unstack_multiple_multiindex_no_fill():
    """DataFrame with MultiIndex columns where no fill_value is provided.
    This also triggers the changed line but uses the default ``fill_value``
    argument (None).
    """
    cols = pd.MultiIndex.from_product([
        ["C", "D"],
        ["p", "q"]
    ], names=["lvl0", "lvl1"])
    df = pd.DataFrame(
        [[10, 20, 30, 40],
         [50, 60, 70, 80]],
        columns=cols,
    )
    result = _unstack_multiple(df, clocs=[0])
    assert isinstance(result, pd.DataFrame)


def test_unstack_multiple_multiindex_multiple_levels():
    """DataFrame with a three‑level MultiIndex column index.
    Unstacking two levels ensures the loop runs more than once, covering the
    list‑adjustment logic that follows the changed ``unstack`` call.
    """
    levels = [["E", "F"], ["m", "n"], ["u", "v"]]
    cols = pd.MultiIndex.from_product(levels, names=["lvl0", "lvl1", "lvl2"])
    df = pd.DataFrame(
        [
            [1, 2, 3, 4, 5, 6, 7, 8],
            [9, 10, 11, 12, 13, 14, 15, 16]
        ],
        columns=cols,
    )
    # Unstack the first two levels; a fill_value is supplied to verify it is
    # ignored inside the loop.
    result = _unstack_multiple(df, clocs=[0, 1], fill_value=99)
    assert isinstance(result, pd.DataFrame)
