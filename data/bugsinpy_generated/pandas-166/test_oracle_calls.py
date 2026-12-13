import pandas as pd


def test_join_compat_left_concat_sort():
    # DataFrames with unique indexes to trigger the ``can_concat`` path
    df_self = pd.DataFrame({"a": [1, 2]}, index=[0, 1])
    df_other = pd.DataFrame({"b": [3, 4]}, index=[0, 1])
    # ``how='left'`` forces the branch that uses ``concat`` then ``reindex``
    result = df_self._join_compat([df_other], how="left", sort=True)
    # keep a reference so the call is not optimized away
    _ = result


def test_join_compat_inner_concat_sort():
    # DataFrames with unique indexes to trigger the ``can_concat`` path
    df_self = pd.DataFrame({"a": [5, 6]}, index=[0, 1])
    df_other = pd.DataFrame({"b": [7, 8]}, index=[0, 1])
    # ``how='inner'`` (or any non‑left value) forces the other ``concat`` branch
    result = df_self._join_compat([df_other], how="inner", sort=True)
    _ = result
