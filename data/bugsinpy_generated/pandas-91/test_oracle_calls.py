import pandas as pd
import numpy as np
from pandas import Timedelta, Index


def test_searchsorted_with_numpy_array():
    # TimedeltaIndex with three elements
    idx = pd.TimedeltaIndex(["1 days", "2 days", "3 days"])
    # numpy array of timedeltas (different dtype to trigger conversion)
    arr = np.array(["2 days", "4 days"], dtype="object")
    # This should follow the branch where value is an np.ndarray
    result = idx.searchsorted(arr, side="left")
    # Access result to ensure the call completes
    _ = list(result)


def test_searchsorted_with_index():
    idx = pd.TimedeltaIndex(["1 days", "2 days", "3 days"])
    # pandas Index containing Timedelta objects
    other = Index(pd.to_timedelta(["0 days", "2 days"]))
    # This should follow the same branch as the ndarray case because Index is accepted
    result = idx.searchsorted(other, side="right")
    _ = list(result)


def test_searchsorted_with_scalar():
    idx = pd.TimedeltaIndex(["1 days", "2 days", "3 days"])
    # Scalar string – triggers the else branch converting via Timedelta
    result_str = idx.searchsorted("2 days", side="left")
    # Scalar Timedelta – also triggers the else branch
    result_td = idx.searchsorted(Timedelta("2 days"), side="right")
    _ = list(result_str)
    _ = list(result_td)
