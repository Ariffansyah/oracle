import pytest
import numpy as np
import pandas as pd
from pandas import Period, PeriodIndex, Timestamp
from pandas.core.generic import NDFrame
from pandas.core.indexes.period import PeriodIndex as PI
from pandas.core.resample import TimeGrouper


def test_asof_periodindex_scalar_before_start():
    # PeriodIndex with daily frequency
    idx = PeriodIndex(["2020-01-01", "2020-01-02"], freq="D")
    ser = pd.Series([1, 2], index=idx)
    # 'where' earlier than the first index element
    where = Period("2019-12-31", freq="D")
    # Call asof; should hit the branch where where < start
    result = ser.asof(where)
    # Ensure the call completes without error
    assert isinstance(result, float) or np.isnan(result)


def test_asof_periodindex_scalar_after_start():
    idx = PeriodIndex(["2020-01-01", "2020-01-02", "2020-01-03"], freq="D")
    ser = pd.Series([10, np.nan, 30], index=idx)
    where = Period("2020-01-03", freq="D")
    # This should go through the searchsorted path and skip NaNs
    result = ser.asof(where)
    assert result == 30


def test_asof_periodindex_list():
    idx = PeriodIndex(["2020-01-01", "2020-01-02", "2020-01-04"], freq="D")
    ser = pd.Series([5, np.nan, 15], index=idx)
    where_list = [Period("2020-01-01", freq="D"), Period("2020-01-03", freq="D")]
    result = ser.asof(where_list)
    # Result should be a Series with two entries
    assert isinstance(result, pd.Series)
    assert len(result) == 2


def test_periodindex_searchsorted_period_matching():
    pi = PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    val = Period("2020-02", freq="M")
    pos = pi.searchsorted(val)
    assert isinstance(pos, (int, np.integer))


def test_periodindex_searchsorted_period_mismatch():
    pi = PeriodIndex(["2020-01", "2020-02"], freq="M")
    val = Period("2020-01", freq="D")  # different frequency
    with pytest.raises(TypeError):
        # The function raises a TypeError via raise_on_incompatible
        pi.searchsorted(val)


def test_periodindex_searchsorted_string():
    pi = PeriodIndex(["2020-01", "2020-02", "2020-03"], freq="M")
    pos = pi.searchsorted("2020-02")
    assert isinstance(pos, (int, np.integer))


def test_periodindex_get_string_slice():
    pi = PeriodIndex(["2020-01", "2020-02", "2020-03", "2020-04"], freq="M")
    # Slice by year string, which should be parsed to bounds covering Jan–Dec
    slc = pi._get_string_slice("2020")
    # The slice should be a slice object with integer start/stop
    assert isinstance(slc, slice)
    assert isinstance(slc.start, (int, np.integer))
    assert isinstance(slc.stop, (int, np.integer))


def test_timegrouper_get_period_bins():
    # Create a PeriodIndex with daily frequency
    ax = PeriodIndex(pd.date_range("2020-01-01", periods=5, freq="D"), freq="D")
    # TimeGrouper expects a pandas offset; use MonthEnd for example
    freq = pd.tseries.frequencies.to_offset("M")
    tg = TimeGrouper(freq=freq, convention="start")
    # Call the internal method; it should return bins, labels, etc.
    binner, bins, labels = tg._get_period_bins(ax)
    # Verify that the returned objects are of expected pandas types
    assert isinstance(binner, PeriodIndex)
    assert isinstance(bins, list) or isinstance(bins, np.ndarray)
    assert isinstance(labels, PeriodIndex)
