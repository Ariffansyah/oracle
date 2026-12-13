import pytest
import pandas as pd

def test_interval_with_object_dtype():
    data = [pd.Interval(0, 1), pd.Interval(1, 2)]
    idx = pd.Index(data, dtype=object, closed='right')
    # closed should be propagated to the resulting IntervalIndex (or object Index)
    assert getattr(idx, 'closed', None) == 'right'

def test_interval_with_interval_dtype():
    data = [pd.Interval(0, 1), pd.Interval(1, 2)]
    idx = pd.Index(data, dtype=pd.IntervalDtype(), closed='right')
    assert isinstance(idx, pd.IntervalIndex)
    assert idx.closed == 'right'

def test_period_with_object_dtype():
    data = [pd.Period('2020-01', freq='M')]
    idx = pd.Index(data, dtype=object)
    # When dtype is object the result may be a PeriodIndex cast to object
    assert isinstance(idx, pd.PeriodIndex) or idx.dtype == object

def test_period_without_dtype():
    data = [pd.Period('2020-01', freq='M')]
    idx = pd.Index(data)
    assert isinstance(idx, pd.PeriodIndex)
