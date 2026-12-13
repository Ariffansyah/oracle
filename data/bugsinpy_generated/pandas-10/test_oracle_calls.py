import numpy as np
import pandas as pd
import pytest
from pandas.core.internals.blocks import ExtensionBlock


def _make_block(initial_values):
    """Helper to create an ExtensionBlock with given initial values.
    ``initial_values`` should be a pandas ExtensionArray (e.g., Int64 dtype).
    """
    # placement can be a slice covering the length of the values
    placement = slice(0, len(initial_values))
    return ExtensionBlock(initial_values, placement)


def test_putmask_numpy_matching_len():
    # mask with two True values, new ndarray same length as mask (3)
    mask = np.array([True, False, True])
    new = np.array([100, 200, 300])
    # initial block values as nullable integer ExtensionArray
    init_vals = pd.array([0, 0, 0], dtype="Int64")
    blk = _make_block(init_vals)

    # Call putmask; condition ``isinstance(new, np.ndarray) and len(new)==len(mask)`` is True
    result_blocks = blk.putmask(mask, new, inplace=False)
    result = result_blocks[0]
    # After slicing, only the True positions receive values 100 and 300
    expected = pd.array([100, 0, 300], dtype="Int64")
    assert result.values.equals(expected)


def test_putmask_numpy_mismatched_len():
    # mask with two True values, new ndarray length 2 (different from mask length 3)
    mask = np.array([True, False, True])
    new = np.array([10, 30])  # length 2 matches number of True entries
    init_vals = pd.array([0, 0, 0], dtype="Int64")
    blk = _make_block(init_vals)

    # Condition ``len(new) == len(mask)`` is False, so no slicing occurs
    result_blocks = blk.putmask(mask, new, inplace=False)
    result = result_blocks[0]
    expected = pd.array([10, 0, 30], dtype="Int64")
    assert result.values.equals(expected)


def test_putmask_extensionarray_no_slice():
    # mask with all False so no assignment happens; new is an ExtensionArray
    mask = np.array([False, False, False])
    new = pd.array([7, 8, 9], dtype="Int64")
    init_vals = pd.array([0, 0, 0], dtype="Int64")
    blk = _make_block(init_vals)

    # ``isinstance(new, np.ndarray)`` is False, so the new array is not sliced
    result_blocks = blk.putmask(mask, new, inplace=False)
    result = result_blocks[0]
    # Values should remain unchanged because mask is all False
    expected = pd.array([0, 0, 0], dtype="Int64")
    assert result.values.equals(expected)
