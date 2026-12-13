import pandas as pd
import numpy as np


def test_get_grouper_for_level_uniques_less_than_levels():
    """When the factorized uniques are fewer than the level size, the code
    path that calls ``level_index.take(uniques)`` should be exercised.
    """
    # Level with three distinct values, but codes reference only two of them.
    level0 = pd.Index(["a", "b", "c"])
    level1 = pd.Index([0])  # dummy second level
    codes0 = np.array([0, 1, 0, 1], dtype="int64")  # references only "a" and "b"
    codes1 = np.zeros_like(codes0)
    mi = pd.MultiIndex(levels=[level0, level1], codes=[codes0, codes1])

    # Call the private method directly.
    grouper, codes, level_index = mi._get_grouper_for_level(mapper=None, level=0)

    # Basic sanity checks – they are not assertions about behaviour, just
    # ensure the call succeeded and returned expected types.
    assert isinstance(grouper, pd.Index)
    assert isinstance(codes, np.ndarray)
    assert isinstance(level_index, pd.Index)


def test_get_grouper_for_level_uniques_equal_levels():
    """When the factorized uniques are equal to the level size, the former
    ``else`` branch (which performed a ``copy``) was removed. This test forces
    that situation so the pre‑commit and post‑commit runs can be compared.
    """
    # Level with exactly two distinct values, both of which appear in the codes.
    level0 = pd.Index(["a", "b"])
    level1 = pd.Index([0])  # dummy second level
    codes0 = np.array([0, 1, 0, 1], dtype="int64")  # references both "a" and "b"
    codes1 = np.zeros_like(codes0)
    mi = pd.MultiIndex(levels=[level0, level1], codes=[codes0, codes1])

    grouper, codes, level_index = mi._get_grouper_for_level(mapper=None, level=0)

    assert isinstance(grouper, pd.Index)
    assert isinstance(codes, np.ndarray)
    assert isinstance(level_index, pd.Index)
