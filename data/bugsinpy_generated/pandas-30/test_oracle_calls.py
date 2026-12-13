import builtins
import types
import numpy as np
import pandas as pd
import pandas.io.json._json as json_mod
import pytest

# Helper to create a minimal Parser instance without invoking its __init__
def make_parser():
    parser = json_mod.Parser.__new__(json_mod.Parser)
    # Set only the attributes accessed by _try_convert_to_date
    parser.date_unit = None
    parser.min_stamp = 0  # any number works; the numeric‑range check is bypassed for object dtype
    parser._STAMP_UNITS = ("s", "ms", "ns")
    return parser

def test_try_convert_to_date_typeerror_propagates(monkeypatch):
    """When pandas.to_datetime raises TypeError it should *not* be caught after the commit."""
    parser = make_parser()
    data = np.array(["not_a_timestamp"], dtype=object)

    # Replace the module‑level to_datetime used by the Parser with a stub that raises TypeError
    def raise_type_error(*args, **kwargs):
        raise TypeError("forced TypeError for testing")

    monkeypatch.setattr(json_mod, "to_datetime", raise_type_error)

    with pytest.raises(TypeError) as excinfo:
        parser._try_convert_to_date(data)
    assert "forced TypeError" in str(excinfo.value)

def test_try_convert_to_date_valueerror_caught(monkeypatch):
    """When pandas.to_datetime raises ValueError it should be caught and the function should return (data, False)."""
    parser = make_parser()
    data = np.array(["invalid_timestamp"], dtype=object)

    def raise_value_error(*args, **kwargs):
        raise ValueError("forced ValueError for testing")

    monkeypatch.setattr(json_mod, "to_datetime", raise_value_error)

    result_data, success = parser._try_convert_to_date(data)
    # The original data should be returned unchanged and success flag should be False
    assert result_data is data
    assert success is False

def test_try_convert_to_date_success(monkeypatch):
    """When pandas.to_datetime succeeds the function should return the converted array and True."""
    parser = make_parser()
    data = np.array(["2020-01-01"], dtype=object)

    # Create a dummy datetime64 array to mimic successful conversion
    converted = np.array([np.datetime64("2020-01-01")], dtype="datetime64[ns]")

    def fake_to_datetime(arr, *args, **kwargs):
        # Ensure the function receives the original data (object dtype)
        assert isinstance(arr, np.ndarray)
        assert arr.dtype == object
        return converted

    monkeypatch.setattr(json_mod, "to_datetime", fake_to_datetime)

    result_data, success = parser._try_convert_to_date(data)
    # The returned array should be the one produced by the stub and success flag True
    assert np.array_equal(result_data, converted)
    assert success is True
