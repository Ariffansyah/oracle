import numpy as np
import pandas as pd
import pytest

from pandas.core.internals.blocks import make_block, ObjectBlock

# Helper to create a simple numeric block (FloatBlock)
def _numeric_block():
    values = np.arange(6, dtype=float).reshape(2, 3)
    return make_block(values)

# Helper to create a categorical extension block
def _categorical_block():
    cat = pd.Categorical(["a", "b", "a"])
    return make_block(cat)

# Helper to create a datetime with tz block
def _datetime_tz_block():
    dt = pd.date_range("2020-01-01", periods=3, tz="UTC")
    return make_block(dt)


def test_block_setitem_exact_match():
    """Trigger the exact‑match branch that was inlined in the commit."""
    blk = _numeric_block()
    # Use a full‑slice indexer and a value array that matches shape exactly
    new_vals = (np.arange(6, dtype=float) * 10).reshape(2, 3)
    result = blk.setitem(slice(None), new_vals)
    # No assertions – the test runner records the call/return.
    assert isinstance(result, type(blk))


def test_block_setitem_else_branch():
    """Trigger the generic else branch (non‑exact match)."""
    blk = _numeric_block()
    # Index only the first row; value shape does not match the whole block
    result = blk.setitem(slice(0, 1), [100.0, 101.0, 102.0])
    assert isinstance(result, type(blk))


def test_block_setitem_empty_indexer():
    """Exercise the empty‑indexer early‑exit path."""
    blk = _numeric_block()
    empty_idx = np.array([], dtype=int)
    # Value can be an empty list – the function should simply pass
    result = blk.setitem(empty_idx, [])
    assert isinstance(result, type(blk))


def test_extensionblock_setitem_tuple_indexer():
    """ExtensionBlock.setitem should handle a tuple indexer correctly."""
    blk = _categorical_block()
    # Provide a tuple indexer; the method will unwrap it to the first element
    result = blk.setitem((slice(None),), pd.Categorical(["b", "a", "b"]))
    assert isinstance(result, type(blk))


def test_datetime_tzblock_setitem_can_hold():
    """When the value can be held, DatetimeTZBlock delegates to super().setitem."""
    blk = _datetime_tz_block()
    # Same dtype (datetime64[ns, UTC]) – should go through the super call
    new_vals = pd.date_range("2020-01-02", periods=3, tz="UTC")
    result = blk.setitem(slice(None), new_vals)
    # The returned block may be a DatetimeTZBlock or a subclass; just ensure no error
    assert isinstance(result, type(blk))


def test_datetime_tzblock_setitem_promote_to_object():
    """When the value cannot be stored, DatetimeTZBlock promotes to ObjectBlock."""
    blk = _datetime_tz_block()
    # Provide string values that cannot be stored in a datetime‑tz block
    result = blk.setitem(slice(None), ["foo", "bar", "baz"])
    # The promotion creates an ObjectBlock
    assert isinstance(result, ObjectBlock)
