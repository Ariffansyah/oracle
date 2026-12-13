import numpy as np
from pandas.core import algorithms as alg

def test_diff_boolean():
    # Boolean array should follow the generic subtraction path (no XOR handling)
    arr = np.array([True, False, True, True], dtype=bool)
    result = alg.diff(arr, 1, axis=0)
    # Access result to ensure the computation was performed
    _ = result

def test_diff_integer():
    # Integer array triggers the integer‑to‑float conversion branch
    arr = np.array([1, 2, 4, 7], dtype=int)
    result = alg.diff(arr, 2, axis=0)
    _ = result

def test_diff_timedelta():
    # Timedelta array exercises the needs_i8_conversion and is_timedelta logic
    arr = np.array(["1 days", "2 days", "NaT", "4 days"], dtype="timedelta64[ns]")
    result = alg.diff(arr, 1, axis=0)
    _ = result

def test_diff_float():
    # Float array follows the default subtraction path
    arr = np.array([0.5, 1.5, 3.0], dtype=float)
    result = alg.diff(arr, 1, axis=0)
    _ = result
