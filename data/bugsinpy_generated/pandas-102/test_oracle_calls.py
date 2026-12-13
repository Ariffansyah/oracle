import numpy as np
import pandas as pd
from pandas.core.internals.construction import init_ndarray

def test_init_ndarray_extension_dtype_2d_array():
    # 2D numpy array to trigger the removed splitting logic when dtype is an ExtensionDtype
    values = np.arange(6).reshape(2, 3)
    # Use a pandas ExtensionDtype (nullable integer) to activate the extension‑array branch
    dtype = pd.Int64Dtype()
    # columns and index are left as None to hit the default handling
    manager = init_ndarray(values, index=None, columns=None, dtype=dtype, copy=False)
    # The test purpose is to exercise the code paths; no assertions are needed.
