import pandas as pd
import pytest


def test_series_rename_scalar():
    """Rename with a scalar should change the Series name (non‑mapping branch)."""
    s = pd.Series([1, 2, 3])
    # scalar string – triggers non_mapping path
    s_renamed = s.rename("my_name")
    # original Series should keep its original name (None)
    assert s.name is None
    # renamed Series should have the new name
    assert s_renamed.name == "my_name"


def test_series_rename_list_like_non_mapping():
    """Rename with a list‑like that is not a dict should also change the name."""
    s = pd.Series([1, 2, 3])
    new_name = ["a", "b", "c"]
    s_renamed = s.rename(new_name)
    assert s.name is None
    assert s_renamed.name == new_name


def test_series_rename_callable_mapping():
    """Rename with a callable should delegate to the superclass (mapping branch)."""
    s = pd.Series([1, 2, 3])
    # callable adds 10 to each index label
    s_renamed = s.rename(lambda x: x + 10)
    # original index unchanged
    assert list(s.index) == [0, 1, 2]
    # renamed index should be shifted by 10
    assert list(s_renamed.index) == [10, 11, 12]


def test_series_rename_dict_mapping():
    """Rename with a dict‑like mapping should also delegate to the superclass."""
    s = pd.Series([1, 2, 3])
    mapping = {0: 5, 1: 6, 2: 7}
    s_renamed = s.rename(mapping)
    assert list(s.index) == [0, 1, 2]
    assert list(s_renamed.index) == [5, 6, 7]
