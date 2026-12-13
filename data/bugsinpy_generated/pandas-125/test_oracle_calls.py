import re
import numpy as np
import pandas as pd
from pandas.core.internals.blocks import (
    FloatBlock,
    BoolBlock,
    ObjectBlock,
    Block,
)

# Helper to create a simple placement for a single column
def _placement():
    return [0]

def test_block_replace_non_holdable_scalar_inplace_false():
    # FloatBlock cannot hold a string scalar
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    # to_replace is a string, not holdable; should return a list with a copy
    result = blk.replace("a", 0, inplace=False)
    # result is a list of blocks; we just exercise the code path
    assert isinstance(result, list)
    assert isinstance(result[0], FloatBlock)

def test_block_replace_non_holdable_scalar_inplace_true():
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    result = blk.replace("a", 0, inplace=True)
    assert isinstance(result, list)
    assert result[0] is blk

def test_block_replace_list_mixed_holdable():
    # Mixed list: only 2.0 is holdable by FloatBlock
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    result = blk.replace(["x", 2.0, "y"], 9.0, inplace=False)
    assert isinstance(result, list)
    # The replacement should have occurred for the holdable element (2.0 -> 9.0)
    np.testing.assert_array_equal(result[0].values, np.array([1.0, 9.0, 3.0]))

def test_block_replace_no_match_mask_false():
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    # 99.0 does not exist, mask will be all False
    result = blk.replace(99.0, 0.0, inplace=False)
    assert isinstance(result, list)
    # Should be a copy, values unchanged
    np.testing.assert_array_equal(result[0].values, np.array([1.0, 2.0, 3.0]))

def test_block_replace_successful_putmask():
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    result = blk.replace(2.0, 20.0, inplace=False)
    assert isinstance(result, list)
    np.testing.assert_array_equal(result[0].values, np.array([1.0, 20.0, 3.0]))

def test_block_replace_type_error_triggers_object_cast():
    # Replacing a float with a string forces a TypeError inside putmask
    blk = FloatBlock(np.array([1.0, 2.0, 3.0]), placement=_placement())
    result = blk.replace(2.0, "bad", inplace=False)
    assert isinstance(result, list)
    # After casting to object, replacement should succeed
    assert isinstance(result[0], ObjectBlock)
    np.testing.assert_array_equal(result[0].values, np.array([1.0, "bad", 3.0], dtype=object))

def test_boolblock_replace_uncastable_to_bool():
    blk = BoolBlock(np.array([True, False, True]), placement=_placement())
    # "a" cannot be cast to bool, should return the original block unchanged
    result = blk.replace("a", False, inplace=False)
    assert isinstance(result, list)
    assert result[0] is blk

def test_boolblock_replace_castable_to_bool():
    blk = BoolBlock(np.array([True, False, True]), placement=_placement())
    # 1 is castable to bool (True); should delegate to Block.replace
    result = blk.replace(1, False, inplace=False)
    assert isinstance(result, list)
    np.testing.assert_array_equal(result[0].values, np.array([False, False, False]))

def test_objectblock_replace_regex_single():
    blk = ObjectBlock(np.array(["apple", "banana", "cherry"], dtype=object), placement=_placement())
    # Use a regex pattern to replace any string containing 'a' with 'X'
    pattern = re.compile(r"a")
    result = blk.replace(pattern, "X", inplace=False)
    assert isinstance(result, list)
    np.testing.assert_array_equal(result[0].values, np.array(["Xpple", "bXnana", "cherry"], dtype=object))

def test_objectblock_replace_both_lists():
    blk = ObjectBlock(np.array(["cat", "dog", "mouse"], dtype=object), placement=_placement())
    to_replace = ["cat", "dog"]
    values = ["lion", "wolf"]
    result = blk.replace(to_replace, values, inplace=False)
    assert isinstance(result, list)
    np.testing.assert_array_equal(result[0].values, np.array(["lion", "wolf", "mouse"], dtype=object))

def test_objectblock_replace_list_regex_true():
    blk = ObjectBlock(np.array(["foo1", "bar2", "baz3"], dtype=object), placement=_placement())
    # Replace any digit with 'X' using a list of regex patterns
    to_replace = [re.compile(r"1"), re.compile(r"2")]
    result = blk.replace(to_replace, "X", inplace=False, regex=True)
    assert isinstance(result, list)
    np.testing.assert_array_equal(result[0].values, np.array(["fooX", "barX", "baz3"], dtype=object))

def test_objectblock_replace_fallback_to_super():
    # Neither list nor regex; should fall back to Block.replace (which will copy)
    blk = ObjectBlock(np.array(["a", "b", "c"], dtype=object), placement=_placement())
    result = blk.replace("z", "Z", inplace=False)
    assert isinstance(result, list)
    # No match, so values stay the same
    np.testing.assert_array_equal(result[0].values, np.array(["a", "b", "c"], dtype=object))
