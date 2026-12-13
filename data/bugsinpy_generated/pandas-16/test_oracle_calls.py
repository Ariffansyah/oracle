import datetime
import pytest
import numpy as np
import pandas as pd

# Tests for DatetimeIndexOpsMixin._get_addsub_freq

def test_get_addsub_freq_period_dtype():
    # is_period_dtype(self.dtype) should be True
    idx = pd.PeriodIndex(["2020-01", "2020-02"], freq="D")
    # other can be any object; the method should return self.freq
    idx._get_addsub_freq(1)


def test_get_addsub_freq_no_freq():
    # self.freq is None
    idx = pd.DatetimeIndex(["2020-01-01"], freq=None)
    idx._get_addsub_freq(5)


def test_get_addsub_freq_scalar_na():
    # lib.is_scalar(other) and isna(other) branch
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    idx._get_addsub_freq(np.nan)


def test_get_addsub_freq_tick_self_tick():
    # self.freq is a Tick and other is a Tick
    idx = pd.DatetimeIndex(["2020-01-01"], freq="H")
    other = pd.tseries.offsets.Hour()
    idx._get_addsub_freq(other)


def test_get_addsub_freq_tick_self_not_tick():
    # self.freq is not a Tick but other is a Tick
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = pd.tseries.offsets.Hour()
    idx._get_addsub_freq(other)


def test_get_addsub_freq_dateoffset():
    # other is a DateOffset (but not a Tick)
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = pd.tseries.offsets.MonthEnd()
    idx._get_addsub_freq(other)


def test_get_addsub_freq_datetime():
    # other is a datetime.datetime instance
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = datetime.datetime(2020, 1, 1)
    idx._get_addsub_freq(other)


def test_get_addsub_freq_timedelta64_dtype():
    # other is an array with timedelta64 dtype
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = np.array([np.timedelta64(1, "D")])
    idx._get_addsub_freq(other)


def test_get_addsub_freq_object_dtype():
    # other is an object dtype array
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = np.array([object()], dtype=object)
    idx._get_addsub_freq(other)


def test_get_addsub_freq_datetime64_any_dtype():
    # other is an array with datetime64 dtype
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    other = np.array(["2020-01-02"], dtype="datetime64[ns]")
    idx._get_addsub_freq(other)


def test_get_addsub_freq_notimplemented():
    # Path that raises NotImplementedError
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    with pytest.raises(NotImplementedError):
        idx._get_addsub_freq("abc")

# Tests that exercise the wrapped arithmetic operation created by _make_wrapped_arith_op_with_freq

def test_wrapped_addition_with_tick():
    # Adding a Tick to a DatetimeIndex triggers the wrapper
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    result = idx + pd.tseries.offsets.Hour()
    # Ensure the operation completed; result is a DatetimeIndex
    assert isinstance(result, pd.DatetimeIndex)


def test_wrapped_addition_scalar_na():
    # Adding a NaN scalar should go through the wrapper without error
    idx = pd.DatetimeIndex(["2020-01-01"], freq="D")
    result = idx + np.nan
    assert isinstance(result, pd.DatetimeIndex)
