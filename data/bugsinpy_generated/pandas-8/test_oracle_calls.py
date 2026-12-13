import numpy as np
import pandas as pd
import pytest

from pandas.core.internals.blocks import Block, BoolBlock, ObjectBlock, CategoricalBlock


def test_block_replace_no_mask_inplace_true():
    # Block with integer values, replace a value that does not exist
    blk = Block(np.array([1, 2, 3]), slice(0, 3))
    result = blk.replace(to_replace=99, value=0, inplace=True)
    # The new branch should return a list containing the original block
    assert isinstance(result, list)
    assert result[0] is blk


def test_block_replace_no_mask_inplace_false():
    blk = Block(np.array([1, 2, 3]), slice(0, 3))
    result = blk.replace(to_replace=99, value=0, inplace=False)
    # The new branch should return a list with a copy of the block
    assert isinstance(result, list)
    new_blk = result[0]
    assert isinstance(new_blk, Block)
    assert new_blk is not blk
    np.testing.assert_array_equal(new_blk.values, blk.values)


def test_boolblock_replace_non_castable():
    # to_replace cannot be cast to bool, should return the block unchanged
    blk = BoolBlock(np.array([True, False, True]), slice(0, 3))
    result = blk.replace(to_replace="a", value=False, inplace=False)
    assert result is blk


def test_boolblock_replace_no_mask_inplace_false():
    # to_replace is castable to bool but does not match any element
    blk = BoolBlock(np.array([True, False, True]), slice(0, 3))
    result = blk.replace(to_replace=2, value=False, inplace=False)
    # mask.any() is False, so we get a copy in a list
    assert isinstance(result, list)
    new_blk = result[0]
    assert isinstance(new_blk, BoolBlock)
    assert new_blk is not blk
    np.testing.assert_array_equal(new_blk.values, blk.values)


def test_boolblock_replace_no_mask_inplace_true():
    blk = BoolBlock(np.array([True, False, True]), slice(0, 3))
    result = blk.replace(to_replace=2, value=False, inplace=True)
    # inplace=True should return the original block inside a list
    assert isinstance(result, list)
    assert result[0] is blk


def test_objectblock_replace_no_mask_inplace_false():
    blk = ObjectBlock(np.array(["a", "b", "c"], dtype=object), slice(0, 3))
    result = blk.replace(to_replace="x", value="y", inplace=False)
    # No match -> mask.any() is False, returns a copy in a list
    assert isinstance(result, list)
    new_blk = result[0]
    assert isinstance(new_blk, ObjectBlock)
    assert new_blk is not blk
    np.testing.assert_array_equal(new_blk.values, blk.values)


def test_objectblock_replace_no_mask_inplace_true():
    blk = ObjectBlock(np.array(["a", "b", "c"], dtype=object), slice(0, 3))
    result = blk.replace(to_replace="x", value="y", inplace=True)
    # inplace=True returns the original block inside a list
    assert isinstance(result, list)
    assert result[0] is blk


def test_categoricalblock_replace_no_change():
    cat = pd.Categorical(["a", "b", "c"])
    blk = CategoricalBlock(cat, slice(0, 3))
    result = blk.replace(to_replace="x", value="y", inplace=False)
    # CategoricalBlock.replace always returns a block (copy when not inplace)
    assert isinstance(result, CategoricalBlock)
    # Values should be unchanged because the element to replace does not exist
    np.testing.assert_array_equal(result.values, blk.values)
