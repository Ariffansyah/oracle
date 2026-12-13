import pandas as pd
import numpy as np
from pandas.core.tools.datetimes import _convert_listlike_datetimes


def test_convert_datetimeindex_non_utc_tz():
    """Pass a DatetimeIndex with an existing UTC tz and request a different tz.
    In the pre‑commit version this would have called ``arg.tz_localize(tz)``;
    after the commit the function returns the original ``arg`` unchanged.
    """
    idx = pd.DatetimeIndex(["2021-01-01", "2021-01-02"], tz="UTC")
    result = _convert_listlike_datetimes(
        arg=idx,
        box=False,
        format=None,
        name=None,
        tz="America/New_York",
        unit=None,
        errors="raise",
        infer_datetime_format=False,
        dayfirst=False,
        yearfirst=False,
        exact=False,
    )
    # The function should return a DatetimeIndex (unchanged) after the commit.
    assert isinstance(result, pd.DatetimeIndex)
    # The timezone should remain the original UTC tz.
    assert result.tz.zone == "UTC"


def test_convert_datetimeindex_utc_tz():
    """Pass a DatetimeIndex with UTC tz and request tz='utc'.
    This exercises the ``if tz == 'utc'`` branch which remains unchanged.
    """
    idx = pd.DatetimeIndex(["2021-01-01", "2021-01-02"], tz="UTC")
    result = _convert_listlike_datetimes(
        arg=idx,
        box=False,
        format=None,
        name=None,
        tz="utc",
        unit=None,
        errors="raise",
        infer_datetime_format=False,
        dayfirst=False,
        yearfirst=False,
        exact=False,
    )
    assert isinstance(result, pd.DatetimeIndex)
    assert result.tz.zone == "UTC"


def test_convert_numpy_datetime64tz_array():
    """Pass a raw NumPy ``datetime64[ns, tz]`` array that is not a Pandas
    ``DatetimeIndex`` or ``DatetimeArray``. The function should construct a
    ``DatetimeIndex`` with the supplied ``tz``.
    """
    arr = np.array(["2021-01-01", "2021-01-02"], dtype="datetime64[ns, UTC]")
    result = _convert_listlike_datetimes(
        arg=arr,
        box=True,
        format=None,
        name="test",
        tz="America/New_York",
        unit=None,
        errors="raise",
        infer_datetime_format=False,
        dayfirst=False,
        yearfirst=False,
        exact=False,
    )
    assert isinstance(result, pd.DatetimeIndex)
    assert result.tz.zone == "America/New_York"
    assert result.name == "test"
