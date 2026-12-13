import pytest
import pandas as pd
from pandas.core.arrays.timedeltas import TimedeltaArray
from pandas.core.indexes.timedeltas import TimedeltaIndex


def test_timedeltaindex_with_timedeltaarray_no_freq():
    """Data is a TimedeltaArray and freq is None – the original condition path."""
    data = TimedeltaArray([pd.Timedelta(days=1), pd.Timedelta(days=2)])
    idx = TimedeltaIndex(data=data, freq=None, copy=False)
    assert isinstance(idx, TimedeltaIndex)


def test_timedeltaindex_with_timedeltaarray_with_freq():
    """Data is a TimedeltaArray but freq is provided – exercised after the change."""
    data = TimedeltaArray([pd.Timedelta(days=3), pd.Timedelta(days=4)])
    idx = TimedeltaIndex(data=data, freq="D", copy=False)
    assert isinstance(idx, TimedeltaIndex)


def test_timedeltaindex_with_timedeltaarray_copy():
    """Data is a TimedeltaArray with copy=True – triggers the copy branch inside the block."""
    data = TimedeltaArray([pd.Timedelta(days=5), pd.Timedelta(days=6)])
    idx = TimedeltaIndex(data=data, copy=True)
    assert isinstance(idx, TimedeltaIndex)


def test_timedeltaindex_with_timedeltaindex_shallow_copy():
    """Pass an existing TimedeltaIndex (not a TimedeltaArray) to hit the later branch."""
    original = TimedeltaIndex([pd.Timedelta(days=7), pd.Timedelta(days=8)], name="orig")
    idx = TimedeltaIndex(data=original, freq=None, name=None, copy=False)
    assert isinstance(idx, TimedeltaIndex)


def test_timedeltaindex_with_non_timedeltaarray():
    """Pass a plain list of strings – ensures the code path that does not involve TimedeltaArray is exercised."""
    data = ["9 days", "10 days"]
    idx = TimedeltaIndex(data=data)
    assert isinstance(idx, TimedeltaIndex)
