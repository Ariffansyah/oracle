import numpy as np
import pandas as pd
import pytest

# Import the functions/classes directly from pandas core modules
from pandas.core import nanops
from pandas.core.series import Series


def test_nanstd_with_float_series():
    """Call nanstd on a float Series containing NaN to exercise the updated return path.
    """
    # Series with float dtype and a NaN value
    s = pd.Series([1.0, np.nan, 2.0, 3.0])
    # nanstd expects an array-like; passing the Series works because pandas will
    # treat it as an ndarray via the underlying values attribute.
    result = nanops.nanstd(s)
    # Record the result (no assertion needed for the recording test)
    _ = result


def test_nanstd_with_int_series():
    """Call nanstd on an integer Series (no NaNs) to hit the dtype handling path.
    """
    s = pd.Series([1, 2, 3, 4])
    result = nanops.nanstd(s)
    _ = result


def test_series_reduce_with_numpy_delegate():
    """Trigger the ndarray branch of Series._reduce.

    The delegate is a plain ``np.ndarray`` (the underlying values of a normal
    Series). We provide a simple reduction operation that accepts ``skipna``
    and returns the sum of the array. This exercises the ``isinstance(delegate,
    np.ndarray)`` block that was present in the diff.
    """
    s = pd.Series([1, 2, 3, 4])

    def sum_op(arr, skipna=True, **kw):
        # ``skipna`` is ignored for integer data, but the signature matches the
        # expectation of ``Series._reduce``.
        return np.sum(arr)

    # ``numeric_only`` set to False to avoid the NotImplementedError path.
    result = s._reduce(op=sum_op, name="sum", axis=None, skipna=True, numeric_only=False)
    _ = result


def test_series_reduce_numeric_only_raises():
    """Ensure the ``numeric_only=True`` path raises the expected NotImplementedError.

    This also goes through the same ``np.ndarray`` branch before hitting the
    explicit raise.
    """
    s = pd.Series([1, 2, 3, 4])

    def dummy_op(arr, skipna=True, **kw):
        return np.mean(arr)

    with pytest.raises(NotImplementedError):
        s._reduce(op=dummy_op, name="mean", axis=None, skipna=True, numeric_only=True)
