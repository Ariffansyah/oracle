import pandas as pd
import pytest


def test_intersection_empty_range():
    # self ends before other starts, should trigger the empty branch (end < start)
    idx_self = pd.DatetimeIndex(["2021-01-01", "2021-01-02"])
    idx_other = pd.DatetimeIndex(["2021-01-03"])
    result = idx_self.intersection(idx_other)
    # The result is expected to be an empty DatetimeIndex; we just record it.
    _ = result


def test_intersection_nonempty_same_order():
    # Overlapping ranges where self starts earlier than other; triggers the else branch.
    idx_self = pd.DatetimeIndex(["2021-01-01", "2021-01-02", "2021-01-03"])
    idx_other = pd.DatetimeIndex(["2021-01-02", "2021-01-04"])
    result = idx_self.intersection(idx_other)
    _ = result


def test_intersection_nonempty_swapped_order():
    # Overlapping ranges where self starts later than other; tests the left/right swap.
    idx_self = pd.DatetimeIndex(["2021-01-03", "2021-01-04"])
    idx_other = pd.DatetimeIndex(["2021-01-02", "2021-01-03"])
    result = idx_self.intersection(idx_other)
    _ = result
