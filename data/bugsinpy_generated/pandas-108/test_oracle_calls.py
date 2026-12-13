import numpy as np
import pandas as pd


def test_infer_dtype_from_scalar_interval():
    """Ensure that an ``Interval`` scalar falls back to ``object`` dtype after the commit.

    The original implementation returned an ``IntervalDtype``; the updated code
    no longer contains that branch, so the function should now return ``np.object_``
    and the original value unchanged.
    """
    from pandas.core.dtypes.cast import infer_dtype_from_scalar

    interval = pd.Interval(left=0, right=1, closed="right")
    dtype, val = infer_dtype_from_scalar(interval)

    assert dtype == np.object_, "Expected object dtype for Interval after removal of Interval handling"
    assert val is interval, "The returned value should be the original Interval instance"


def test_infer_dtype_from_scalar_period():
    """Check that ``Period`` handling is unchanged.

    When ``pandas_dtype=True`` and the scalar is a ``Period`` the function should
    return a ``PeriodDtype`` with the same frequency and the ordinal value of the
    period.
    """
    from pandas.core.dtypes.cast import infer_dtype_from_scalar
    from pandas.core.dtypes.dtypes import PeriodDtype

    period = pd.Period("2020-01", freq="M")
    dtype, val = infer_dtype_from_scalar(period, pandas_dtype=True)

    assert isinstance(dtype, PeriodDtype), "Expected a PeriodDtype for Period scalar"
    assert dtype.freq == period.freq, "PeriodDtype frequency should match the Period's frequency"
    assert val == period.ordinal, "Returned value should be the ordinal of the Period"
