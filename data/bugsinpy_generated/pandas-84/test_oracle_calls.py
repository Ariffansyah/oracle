import pytest
import pandas as pd
from pandas.core.reshape.reshape import _unstack_multiple

def test_unstack_multiple_with_tuple_name():
    # Create a MultiIndex where one level name is a tuple
    idx = pd.MultiIndex.from_product(
        [["A", "B"], [1, 2]],
        names=[("foo", "bar"), "num"],
    )
    s = pd.Series([10, 20, 30, 40], index=idx)
    # Pass the tuple name directly as clocs (the removed special‑case handling
    # would have wrapped it in a list). After the commit this should raise a
    # KeyError when _get_level_number cannot find the individual string names.
    _unstack_multiple(s, ("foo", "bar"))


def test_unstack_multiple_basic_unstack():
    # Normal usage with a list of level names – should execute without error.
    idx = pd.MultiIndex.from_product(
        [["A", "B"], [1, 2]],
        names=["letter", "num"],
    )
    s = pd.Series([10, 20, 30, 40], index=idx)
    # Unstack on the 'letter' level.
    _unstack_multiple(s, ["letter"])
