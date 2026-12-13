import numpy as np
from pandas.core.arrays.numpy_ import PandasArray

def test_setitem_promote_scalar():
    arr = PandasArray(np.array([1, 2, 3], dtype=np.int64))
    arr[0] = 1.5

def test_setitem_no_promote_scalar():
    arr = PandasArray(np.array([1, 2, 3], dtype=np.int64))
    arr[1] = 5

def test_setitem_promote_list_key():
    arr = PandasArray(np.array([1, 2, 3], dtype=np.int64))
    arr[[0, 2]] = [1.5, 2.5]

def test_setitem_no_promote_list_key():
    arr = PandasArray(np.array([1, 2, 3], dtype=np.int64))
    arr[[0, 2]] = [4, 5]
