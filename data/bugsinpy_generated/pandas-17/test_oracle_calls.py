import datetime
import numpy as np
import pandas as pd
from pandas._libs import lib
from pandas.core.arrays.datetimelike import DatetimeLikeArrayMixin


class DummyArray(DatetimeLikeArrayMixin):
    """A minimal concrete subclass of DatetimeLikeArrayMixin for testing.

    Only the attributes accessed by ``_validate_insert_value`` are provided.
    """

    def __init__(self, dtype):
        # ``dtype`` is required by ``is_valid_nat_for_dtype``.
        self.dtype = dtype
        # Scalars that the mixin recognises as valid datetime‑like scalars.
        self._recognized_scalars = (pd.Timestamp, datetime.datetime, np.datetime64)
        # Function used to coerce a recognised scalar to the internal scalar type.
        self._scalar_type = pd.Timestamp

    # ``_validate_insert_value`` returns the (possibly coerced) value, so we expose it
    # directly for the tests.


def test_validate_insert_recognized_scalar():
    """When the value is a recognised scalar it should be coerced to ``_scalar_type``.
    """
    arr = DummyArray(pd.DatetimeTZDtype(tz=None))
    # Use a plain ``datetime.datetime`` which is in ``_recognized_scalars``.
    raw = datetime.datetime(2020, 1, 1, 12, 30, 45)
    result = arr._validate_insert_value(raw)
    # The mixin should convert it to a ``pd.Timestamp`` preserving the same moment.
    assert isinstance(result, pd.Timestamp)
    assert result == pd.Timestamp(raw)


def test_validate_insert_nat():
    """When the value is a valid ``NaT`` for the dtype it should be returned unchanged.
    """
    arr = DummyArray(pd.DatetimeTZDtype(tz=None))
    raw = pd.NaT
    result = arr._validate_insert_value(raw)
    # ``NaT`` should be returned as‑is.
    assert result is pd.NaT


def test_validate_insert_invalid_scalar_raises():
    """A scalar that is not recognised but is ``NaN``/``NaT`` should raise ``TypeError``.
    """
    arr = DummyArray(pd.DatetimeTZDtype(tz=None))
    # ``np.nan`` is a scalar, ``isna`` returns True, but it is not in ``_recognized_scalars``.
    raw = np.nan
    try:
        arr._validate_insert_value(raw)
    except TypeError as e:
        # Ensure the error message mentions the class name.
        assert "cannot insert" in str(e)
    else:
        raise AssertionError("TypeError was not raised for invalid scalar")
