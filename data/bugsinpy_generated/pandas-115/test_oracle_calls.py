import numpy as np
import pandas as pd
from pandas.core.missing import interpolate_1d


def test_interpolate_1d_unsorted_inputs():
    # xvalues are deliberately unsorted to hit the changed code path where
    # np.interp is called without sorting the valid indices.
    xvalues = np.array([3.0, 1.0, 2.0, 4.0])
    # Insert a NaN in yvalues at position 1 (corresponding to x=1.0)
    yvalues = np.array([10.0, np.nan, 30.0, 40.0])
    # Call the function; it should execute the line that was changed.
    result = interpolate_1d(xvalues, yvalues)
    # Store result to ensure the call is not optimized away.
    _ = result


def test_interpolate_1d_sorted_inputs():
    # Sorted xvalues – the function will still hit the same line, but the
    # behaviour matches the pre‑commit version because the data are already
    # sorted.
    xvalues = np.array([1.0, 2.0, 3.0, 4.0])
    yvalues = np.array([np.nan, 20.0, 30.0, np.nan])
    result = interpolate_1d(xvalues, yvalues)
    _ = result
