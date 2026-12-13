import numpy as np
import pandas as pd
import pytest
from pandas.core.internals.blocks import (
    Block,
    FloatBlock,
    ComplexBlock,
    IntBlock,
    DatetimeBlock,
    TimeDeltaBlock,
    BoolBlock,
    ObjectBlock,
    ExtensionBlock,
)
from pandas.core.dtypes.common import is_datetime64_dtype, is_timedelta64_dtype

# Helper to create a generic Block instance (using FloatBlock as concrete class)
def make_float_block(arr):
    # placement is required but not used in these tests
    placement = slice(0, len(arr))
    return FloatBlock(np.asarray(arr, dtype=np.float64), placement, ndim=1, dtype=np.float64)


def test_block_set_simple():
    blk = make_float_block([1.0, 2.0, 3.0])
    blk.set(slice(0, 2), np.array([10.0, 20.0]))
    assert np.array_equal(blk.values, np.array([10.0, 20.0, 3.0]))


def test_block_setitem_raises_on_high_ndim_indexer():
    blk = make_float_block([1.0, 2.0])
    high_ndim_indexer = np.array([[0, 1]])  # ndim == 2, blk.ndim == 1
    with pytest.raises(ValueError):
        blk.setitem(high_ndim_indexer, 5.0)


def test_block_setitem_coerce_none_to_nan():
    blk = make_float_block([1.0, 2.0])
    blk.setitem(0, None)
    assert np.isnan(blk.values[0])


def test_block_setitem_dtype_promotion_int_to_float():
    # IntBlock with int dtype, set a float value -> should promote to FloatBlock
    int_arr = np.array([1, 2, 3], dtype=np.int64)
    int_blk = IntBlock(int_arr, slice(0, 3), ndim=1, dtype=int_arr.dtype)
    result_blk = int_blk.setitem(slice(None), np.array([1.5, 2.5, 3.5], dtype=np.float64))
    # After promotion we expect a FloatBlock (or subclass) with float dtype
    assert isinstance(result_blk, FloatBlock)
    assert result_blk.values.dtype == np.float64
    np.testing.assert_array_equal(result_blk.values, np.array([1.5, 2.5, 3.5]))


def test_block_setitem_exact_match_cast():
    blk = make_float_block([1.0, 2.0])
    # indexer selects all, value is int array (different dtype)
    result = blk.setitem(slice(None), np.array([10, 20], dtype=np.int64))
    # Should return a block with int dtype after casting
    assert isinstance(result, FloatBlock)  # still FloatBlock but values cast to int dtype
    assert result.values.dtype == np.int64
    np.testing.assert_array_equal(result.values, np.array([10, 20]))


def test_block_setitem_empty_indexer():
    blk = make_float_block([1.0, 2.0])
    empty_idx = np.array([], dtype=int)
    # Should simply pass without error and leave values unchanged
    result = blk.setitem(empty_idx, np.array([], dtype=float))
    assert result is blk
    np.testing.assert_array_equal(blk.values, np.array([1.0, 2.0]))


def test_block_setitem_scalar_indexer():
    blk = make_float_block([1.0, 2.0, 3.0])
    blk.setitem(1, 99.0)
    assert blk.values[1] == 99.0


def test_extensionblock_should_store_datetimearray():
    # DatetimeBlock inherits ExtensionBlock
    dt_arr = pd.DatetimeIndex(["2020-01-01", "2020-01-02"]).array
    blk = DatetimeBlock(dt_arr.astype("datetime64[ns]"), slice(0, 2), ndim=1, dtype=dt_arr.dtype)
    assert blk.should_store(dt_arr) is True


def test_extensionblock_set_and_setitem():
    # Use a DatetimeBlock for concrete ExtensionBlock behavior
    orig = np.array(["2020-01-01", "2020-01-02"], dtype="datetime64[ns]")
    blk = DatetimeBlock(orig.copy(), slice(0, 2), ndim=1, dtype=orig.dtype)
    # set expects locs list with single element [0]
    blk.set(np.array([0]), np.array(["2020-01-03"], dtype="datetime64[ns]"))
    assert blk.values[0] == np.datetime64("2020-01-03")
    # setitem should modify in place and return self
    result = blk.setitem(1, np.datetime64("2020-01-04"))
    assert result is blk
    assert blk.values[1] == np.datetime64("2020-01-04")


def test_floatblock_should_store():
    blk = make_float_block([0.0, 1.0])
    val = np.array([2.0, 3.0], dtype=np.float64)
    assert blk.should_store(val) is True


def test_complexblock_should_store():
    comp_arr = np.array([1+2j, 3+4j], dtype=np.complex128)
    blk = ComplexBlock(comp_arr, slice(0, 2), ndim=1, dtype=comp_arr.dtype)
    val = np.array([5+6j], dtype=np.complex128)
    assert blk.should_store(val) is True


def test_intblock_should_store():
    int_arr = np.array([1, 2, 3], dtype=np.int64)
    blk = IntBlock(int_arr, slice(0, 3), ndim=1, dtype=int_arr.dtype)
    val = np.array([4, 5], dtype=np.int64)
    assert blk.should_store(val) is True


def test_datetimeblock_should_store():
    dt_arr = np.array(["2021-01-01", "2021-01-02"], dtype="datetime64[ns]")
    blk = DatetimeBlock(dt_arr, slice(0, 2), ndim=1, dtype=dt_arr.dtype)
    val = np.array(["2021-01-03"], dtype="datetime64[ns]")
    assert blk.should_store(val) is True


def test_timedeltablock_should_store():
    td_arr = np.array(["1 days", "2 days"], dtype="timedelta64[ns]")
    blk = TimeDeltaBlock(td_arr, slice(0, 2), ndim=1, dtype=td_arr.dtype)
    val = np.array(["3 days"], dtype="timedelta64[ns]")
    assert blk.should_store(val) is True


def test_boolblock_should_store():
    bool_arr = np.array([True, False, True], dtype=bool)
    blk = BoolBlock(bool_arr, slice(0, 3), ndim=1, dtype=bool_arr.dtype)
    val = np.array([False, True], dtype=bool)
    assert blk.should_store(val) is True


def test_objectblock_should_store():
    obj_arr = np.array(["a", "b"], dtype=object)
    blk = ObjectBlock(obj_arr, slice(0, 2), ndim=1, dtype=obj_arr.dtype)
    val = np.array(["c", "d"], dtype=object)
    # should_store returns True when dtype is not a known extension dtype
    assert blk.should_store(val) is True
