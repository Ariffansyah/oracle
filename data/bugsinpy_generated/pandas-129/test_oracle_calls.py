import numpy as np
import pandas as pd
import pytest
from pandas.core.arrays import TimedeltaArray, DatetimeArray, PeriodArray


def test_rsub_scalar_datetime64_with_timedelta_array():
    # self is a TimedeltaArray (timedelta dtype)
    td = TimedeltaArray(pd.to_timedelta(["1 days", "2 days"]))
    # other is a scalar np.datetime64
    other = np.datetime64("2020-01-10")
    # __rsub__ should wrap the scalar into a DatetimeArray and perform subtraction
    result = td.__rsub__(other)
    # Expected dates: 2020-01-09 and 2020-01-08
    expected = DatetimeArray(np.array(["2020-01-09", "2020-01-08"], dtype="datetime64[ns]"))
    # Compare underlying numpy values
    assert isinstance(result, DatetimeArray)
    np.testing.assert_array_equal(result.asi8, expected.asi8)


def test_rsub_datetimearray_with_timedelta_array():
    td = TimedeltaArray(pd.to_timedelta(["3 days", "5 days"]))
    # other is a DatetimeArray (non‑scalar)
    other = DatetimeArray(np.array(["2020-02-01", "2020-02-10"], dtype="datetime64[ns]"))
    result = td.__rsub__(other)
    expected = DatetimeArray(np.array(["2020-01-29", "2020-02-05"], dtype="datetime64[ns]"))
    assert isinstance(result, DatetimeArray)
    np.testing.assert_array_equal(result.asi8, expected.asi8)


def test_rsub_datetimearray_non_datetime_other_raises():
    # self is a DatetimeArray (datetime dtype)
    dt = DatetimeArray(pd.to_datetime(["2020-01-01", "2020-01-02"]))
    # other is an integer ndarray (not datetime dtype)
    other = np.array([1, 2])
    with pytest.raises(TypeError) as exc:
        dt.__rsub__(other)
    assert "cannot subtract DatetimeArray from ndarray" in str(exc.value)


def test_rsub_periodarray_with_timedelta_raises():
    # self is a PeriodArray (period dtype)
    per = PeriodArray(pd.PeriodIndex(["2020-01", "2020-02"], freq="M"))
    # other is a TimedeltaArray (timedelta dtype)
    td = TimedeltaArray(pd.to_timedelta(["1 days"]))
    with pytest.raises(TypeError) as exc:
        per.__rsub__(td)
    assert "cannot subtract PeriodArray from" in str(exc.value)


def test_rsub_timedeltaarray_integer_other():
    td = TimedeltaArray(pd.to_timedelta(["10 days", "20 days"]))
    other = 5  # integer scalar
    # According to the implementation, this should compute -(self - other)
    expected = -(td - other)
    result = td.__rsub__(other)
    # Both results are TimedeltaArray; compare underlying values
    np.testing.assert_array_equal(result.asi8, expected.asi8)


def test_rsub_timedeltaarray_timedelta_other_default_branch():
    td_self = TimedeltaArray(pd.to_timedelta(["3 days", "7 days"]))
    td_other = TimedeltaArray(pd.to_timedelta(["1 day", "2 days"]))
    # This should follow the final return -(self - other)
    expected = -(td_self - td_other)
    result = td_self.__rsub__(td_other)
    np.testing.assert_array_equal(result.asi8, expected.asi8)
