import numpy as np
import pandas as pd
from pandas.core.ops import missing as missing_ops
import pandas.core.ops as ops


def test_combine_frame_fill_none_series_dispatch_true():
    # Setup DataFrames with same shape and index
    df1 = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    df2 = pd.DataFrame({"a": [5, 6], "b": [7, 8]})
    # Monkey‑patch should_series_dispatch to force the True branch
    original = ops.should_series_dispatch
    ops.should_series_dispatch = lambda self, other, func: True
    try:
        # Use numpy addition as the binary function
        result = df1._combine_frame(df2, np.add)
        # Access result to ensure the code path is exercised
        _ = result.values
    finally:
        ops.should_series_dispatch = original


def test_combine_frame_fill_value_series_dispatch_false():
    df1 = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    df2 = pd.DataFrame({"a": [5, 6], "b": [7, 8]})
    # Force the False branch
    original = ops.should_series_dispatch
    ops.should_series_dispatch = lambda self, other, func: False
    try:
        # Provide a fill_value to trigger the inner _arith_op definition
        result = df1._combine_frame(df2, np.add, fill_value=0)
        _ = result.values
    finally:
        ops.should_series_dispatch = original


def test_combine_match_index_series_dispatch_true():
    df1 = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    s = pd.Series([5, 6], index=df1.index)
    # Force dispatch to series
    original = ops.should_series_dispatch
    ops.should_series_dispatch = lambda self, other, func: True
    try:
        result = df1._combine_match_index(s, np.add)
        _ = result.values
    finally:
        ops.should_series_dispatch = original


def test_combine_match_index_series_dispatch_false():
    df1 = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    s = pd.Series([5, 6], index=df1.index)
    # Force the fast‑path branch
    original = ops.should_series_dispatch
    ops.should_series_dispatch = lambda self, other, func: False
    try:
        result = df1._combine_match_index(s, np.add)
        _ = result.values
    finally:
        ops.should_series_dispatch = original


def test_mask_zero_div_zero_array_input():
    # x contains positive, zero, negative values
    x = np.array([1.0, 0.0, -1.0])
    # y contains zeros with different signs to hit all masks
    y = np.array([0.0, -0.0, 0.0])
    # Perform division that yields infinities / NaN
    result = np.divide(x, y)
    masked = missing_ops.mask_zero_div_zero(x, y, result)
    # Access the array to ensure the masks were applied
    _ = masked.tolist()


def test_mask_zero_div_zero_scalar_denominator():
    x = np.array([1.0, 0.0, -1.0])
    y = 0  # scalar zero
    result = np.divide(x, y)
    masked = missing_ops.mask_zero_div_zero(x, y, result)
    _ = masked.tolist()
