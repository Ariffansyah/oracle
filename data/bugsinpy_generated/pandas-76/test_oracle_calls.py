import numpy as np
import pytest
from pandas.io.json._json import Parser


def test_try_convert_data_overflow_error():
    """Trigger the OverflowError that is no longer caught after the commit.

    The parser attempts to cast an object dtype array containing a very large
    integer to ``int64``. Numpy raises ``OverflowError`` for this operation. The
    recent change removed ``OverflowError`` from the caught exceptions, so the
    error should now propagate.
    """
    parser = Parser()
    # An object array with a value that cannot fit into int64.
    data = np.array([10**20], dtype=object)
    # ``use_dtypes`` and ``convert_dates`` are disabled to reach the block that
    # performs the ``astype('int64')`` conversion.
    with pytest.raises(OverflowError):
        parser._try_convert_data(name="col", data=data, use_dtypes=False, convert_dates=False)


def test_try_convert_data_successful_int_coercion():
    """A normal path where the integer coercion succeeds.

    This ensures that the function still works for values that fit into the
    ``int64`` range and that the surrounding logic remains unchanged.
    """
    parser = Parser()
    # An object array with a small integer that fits into int64.
    data = np.array([42], dtype=object)
    result_data, changed = parser._try_convert_data(name="col", data=data, use_dtypes=False, convert_dates=False)
    # The conversion should succeed, returning an int64 array and ``changed``
    # set to True.
    assert isinstance(result_data, np.ndarray)
    assert result_data.dtype == np.int64
    assert changed is True
