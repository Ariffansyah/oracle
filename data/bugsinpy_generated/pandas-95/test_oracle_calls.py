import pandas as pd
import numpy as np


def test_periodarray_eq_with_int():
    """Compare a PeriodArray to an int, exercising the newly added int handling.
    The wrapper should convert the int to a Period with the same frequency and
    perform the comparison without raising.
    """
    # Create a PeriodArray with daily frequency
    arr = pd.PeriodArray(["2020-01-01", "2020-01-02", "2020-01-03"], freq="D")

    # Compare to an int – this triggers the ``elif isinstance(other, int)`` block
    result = arr == 1

    # The expected result is the same as comparing to the equivalent Period
    expected = arr == pd.Period(1, freq="D")
    assert result.tolist() == expected.tolist()


def test_periodarray_lt_with_int():
    """Compare a PeriodArray to an int using the ``<`` operator.
    This also goes through the new int‑conversion path.
    """
    arr = pd.PeriodArray(["2020-01-01", "2020-01-02", "2020-01-03"], freq="D")

    result = arr < 2
    expected = arr < pd.Period(2, freq="D")
    assert result.tolist() == expected.tolist()
