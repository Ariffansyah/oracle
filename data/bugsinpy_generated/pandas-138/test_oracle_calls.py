import pandas as pd
import numpy as np
from pandas.core.reshape import tile


def test_coerce_bool():
    """Pass a boolean Series to _coerce_to_type.
    The pre‑commit version would have converted it to int64, the post‑commit
    version should leave it unchanged and return dtype=None.
    """
    bool_series = pd.Series([True, False, True])
    # Call the function; the test harness records arguments and return values.
    result, dtype = tile._coerce_to_type(bool_series)
    # No assertions – the recording mechanism will capture the output.


def test_coerce_datetime_tz():
    """Pass a timezone‑aware datetime Series.
    This exercises the ``is_datetime64tz_dtype`` branch.
    """
    dt_tz_series = pd.Series(pd.date_range("2020-01-01", periods=3, tz="UTC"))
    result, dtype = tile._coerce_to_type(dt_tz_series)


def test_coerce_datetime_naive():
    """Pass a naive datetime Series.
    This exercises the ``is_datetime64_dtype`` branch which calls ``to_datetime``.
    """
    dt_series = pd.Series(pd.date_range("2020-01-01", periods=3))
    result, dtype = tile._coerce_to_type(dt_series)


def test_coerce_timedelta():
    """Pass a timedelta Series.
    This exercises the ``is_timedelta64_dtype`` branch which calls ``to_timedelta``.
    """
    td_series = pd.Series(pd.to_timedelta(["1 days", "2 days", pd.NaT]))
    result, dtype = tile._coerce_to_type(td_series)
