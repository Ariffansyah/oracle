import numpy as np
import pandas as pd

# The tests exercise the __setitem__ implementation of pandas.core.arrays.interval.IntervalArray.
# Each test calls the method with inputs that trigger a specific branch that was changed in the commit.
# No assertions are used; any exception or unexpected behavior will be captured by the test runner.

def test_setitem_integer_nan_triggers_float_conversion():
    # Create an IntervalArray backed by integer dtype.
    arr = pd.arrays.IntervalArray([pd.Interval(0, 1), pd.Interval(2, 3)])
    # Setting a NaN on an integer-backed IntervalArray should now convert to float instead of raising.
    arr[0] = np.nan
    # Accessing the internal left/right forces any lazy conversion to happen.
    _ = arr.left[0]
    _ = arr.right[0]


def test_setitem_scalar_interval_no_conversion():
    # IntervalArray with integer dtype, set a normal scalar interval.
    arr = pd.arrays.IntervalArray([pd.Interval(0, 1), pd.Interval(2, 3)])
    arr[1] = pd.Interval(5, 6)
    _ = arr.left[1]
    _ = arr.right[1]


def test_setitem_list_like_intervals():
    # Replace a slice with a list of intervals.
    arr = pd.arrays.IntervalArray([pd.Interval(0, 1), pd.Interval(2, 3), pd.Interval(4, 5)])
    arr[0:2] = [pd.Interval(10, 11), pd.Interval(12, 13)]
    _ = arr.left[:]
    _ = arr.right[:]


def test_setitem_datetime_nat():
    # IntervalArray with datetime dtype; setting NaT should go through the datetime branch.
    arr = pd.arrays.IntervalArray([
        pd.Interval(pd.Timestamp('2020-01-01'), pd.Timestamp('2020-01-02')),
        pd.Interval(pd.Timestamp('2020-02-01'), pd.Timestamp('2020-02-02'))
    ])
    arr[0] = pd.NaT
    _ = arr.left[0]
    _ = arr.right[0]


def test_setitem_timedelta_nat():
    # IntervalArray with timedelta dtype; setting NaT should go through the timedelta branch.
    arr = pd.arrays.IntervalArray([
        pd.Interval(pd.Timedelta(days=1), pd.Timedelta(days=2)),
        pd.Interval(pd.Timedelta(days=3), pd.Timedelta(days=4))
    ])
    arr[1] = pd.NaT
    _ = arr.left[1]
    _ = arr.right[1]
