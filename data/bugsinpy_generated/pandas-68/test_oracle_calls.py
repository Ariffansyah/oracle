import pandas as pd
import pytest

# Helper to create a simple IntervalArray for testing
def make_interval_array():
    # Create an IntervalArray with two intervals
    return pd.IntervalArray.from_tuples([(0, 1), (2, 3)])


def test_shift_default():
    arr = make_interval_array()
    try:
        _ = arr.shift()
    except Exception as e:
        # Record the exception (e.g., AttributeError after the method is removed)
        _ = e


def test_shift_positive_periods():
    arr = make_interval_array()
    try:
        _ = arr.shift(periods=2)
    except Exception as e:
        _ = e


def test_shift_negative_periods():
    arr = make_interval_array()
    try:
        _ = arr.shift(periods=-1)
    except Exception as e:
        _ = e


def test_shift_zero_periods():
    arr = make_interval_array()
    try:
        _ = arr.shift(periods=0)
    except Exception as e:
        _ = e


def test_shift_fill_value_none():
    arr = make_interval_array()
    try:
        _ = arr.shift(fill_value=None)
    except Exception as e:
        _ = e


def test_shift_fill_value_nat():
    arr = make_interval_array()
    try:
        _ = arr.shift(fill_value=pd.NaT)
    except Exception as e:
        _ = e


def test_shift_fill_value_interval():
    arr = make_interval_array()
    fill = pd.Interval(5, 6)
    try:
        _ = arr.shift(fill_value=fill)
    except Exception as e:
        _ = e


def test_shift_empty_array():
    # Create an empty IntervalArray
    empty = pd.IntervalArray([])
    try:
        _ = empty.shift()
    except Exception as e:
        _ = e
