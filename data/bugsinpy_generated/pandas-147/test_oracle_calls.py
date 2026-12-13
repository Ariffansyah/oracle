import warnings
import pytest
import pytz
from pandas.core.dtypes.dtypes import (
    Registry,
    CategoricalDtype,
    DatetimeTZDtype,
    PeriodDtype,
    IntervalDtype,
)
from pandas.tseries.offsets import Day


def test_registry_init():
    reg = Registry()
    # The attribute should be an empty list after initialization
    assert isinstance(reg.dtypes, list)
    assert reg.dtypes == []


def test_categorical_dtype_init_default():
    # Default construction should succeed and call the internal _finalize
    cat = CategoricalDtype()
    # No explicit public attributes are guaranteed, just ensure instance created
    assert isinstance(cat, CategoricalDtype)


def test_datetime_tz_dtype_init_valid():
    dt = DatetimeTZDtype(unit="ns", tz="UTC")
    assert isinstance(dt, DatetimeTZDtype)
    # The unit should be stored unchanged
    assert dt._unit == "ns"


def test_datetime_tz_dtype_init_string_alias_warns():
    # Passing a dtype alias string should trigger a FutureWarning and be parsed
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        dt = DatetimeTZDtype(unit="datetime64[ns, UTC]")
        # A FutureWarning is emitted about the deprecated alias usage
        assert any(isinstance(item.message, FutureWarning) for item in w)
        assert isinstance(dt, DatetimeTZDtype)
        assert dt._unit == "ns"


def test_datetime_tz_dtype_init_unknown_tz():
    with pytest.raises(pytz.UnknownTimeZoneError):
        DatetimeTZDtype(unit="ns", tz="not_a_real_tz")


def test_datetime_tz_dtype_init_missing_tz():
    # tz is explicitly None – the new ``elif tz is None`` branch raises TypeError
    with pytest.raises(TypeError):
        DatetimeTZDtype(unit="ns", tz=None)


def test_datetime_tz_construct_from_string_success():
    dt = DatetimeTZDtype.construct_from_string("datetime64[ns, UTC]")
    assert isinstance(dt, DatetimeTZDtype)
    assert dt._unit == "ns"


def test_datetime_tz_construct_from_string_failure():
    with pytest.raises(TypeError):
        DatetimeTZDtype.construct_from_string("not-a-valid-string")


def test_period_dtype_construct_from_string_with_offset():
    # Using a pandas offset (subclass of ABCDateOffset) should succeed
    pdtype = PeriodDtype.construct_from_string(Day())
    assert isinstance(pdtype, PeriodDtype)


def test_period_dtype_construct_from_string_invalid_string():
    with pytest.raises(TypeError):
        PeriodDtype.construct_from_string("invalid")


def test_interval_dtype_construct_from_string_interval_keyword():
    idtype = IntervalDtype.construct_from_string("interval")
    assert isinstance(idtype, IntervalDtype)


def test_interval_dtype_construct_from_string_regex_match():
    # This string matches the internal regex for IntervalDtype
    idtype = IntervalDtype.construct_from_string("Interval[int64]")
    assert isinstance(idtype, IntervalDtype)


def test_interval_dtype_construct_from_string_invalid_type():
    with pytest.raises(TypeError):
        IntervalDtype.construct_from_string(123)


def test_interval_dtype_construct_from_string_invalid_format():
    with pytest.raises(TypeError):
        IntervalDtype.construct_from_string("notinterval")
