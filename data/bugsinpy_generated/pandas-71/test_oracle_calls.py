import pytest
import numpy as np
import pandas as pd
from pandas.core.reshape.tile import cut
from pandas import IntervalIndex


def test_cut_with_nullable_integer_array_scalar_bins():
    # IntegerArray (nullable integer dtype) triggers the removed branch in older version
    arr = pd.array([1, 2, 3, None, 5], dtype="Int64")
    # Use a scalar number of bins to exercise the integer‑array handling path
    result = cut(arr, 3)
    # The result is recorded; no assertions are made
    return result


def test_cut_with_nullable_integer_array_sequence_bins():
    # Another call with a sequence of bin edges to hit the same removed block
    arr = pd.array([0, 1, 2, None, 4], dtype="Int64")
    bins = [0, 2, 4]
    result = cut(arr, bins)
    return result


def test_cut_invalid_scalar_bins_raises():
    # This call should raise ValueError because bins < 1
    data = [1, 2, 3]
    # Let the exception propagate; the test harness records it
    cut(data, 0)
