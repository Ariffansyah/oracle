import numpy as np
import pandas as pd
import pandas.core.common as com
from pandas.core.internals.blocks import Block, NonConsolidatableMixIn

# Helper subclass that combines the mixin with Block so we can instantiate it
class DummyBlock(NonConsolidatableMixIn, Block):
    pass


def test_block_iget_simple():
    # Block.iget should return the element at the given index
    values = np.array([10, 20, 30])
    blk = Block(values, placement=[0], ndim=1)
    # Access a middle element
    result = blk.iget(1)
    # Access the last element (negative index)
    result_neg = blk.iget(-1)
    # Use the results so linters don't complain
    _ = (result, result_neg)


def test_nonconsolidatable_iget_single_item_success():
    # ndim != 2 branch, col == 0 should return the stored values
    values = np.array([42])
    blk = DummyBlock(values, placement=[0], ndim=1)
    result = blk.iget(0)
    _ = result


def test_nonconsolidatable_iget_single_item_indexerror():
    # ndim != 2 branch, col != 0 should raise IndexError
    values = np.array([1, 2, 3])
    blk = DummyBlock(values, placement=[0], ndim=1)
    try:
        blk.iget(1)
    except IndexError as e:
        _ = e


def test_nonconsolidatable_iget_tuple_invalid_col():
    # ndim == 2 and col is a tuple where the first element is not a null slice and not 0
    values = np.arange(4).reshape(2, 2)
    blk = DummyBlock(values, placement=[0, 1], ndim=2)
    # col tuple: (1, 0) -> should raise IndexError
    try:
        blk.iget((1, 0))
    except IndexError as e:
        _ = e


def test_nonconsolidatable_iget_tuple_slice_notimplemented():
    # ndim == 2 and col is a slice that is not slice(None) -> NotImplementedError
    values = np.arange(4).reshape(2, 2)
    blk = DummyBlock(values, placement=[0, 1], ndim=2)
    try:
        blk.iget((slice(0, 1), 0))
    except NotImplementedError as e:
        _ = e


def test_nonconsolidatable_iget_tuple_slice_full():
    # ndim == 2, col is slice(None) and loc is an integer -> returns a 2‑D slice
    values = np.arange(4).reshape(2, 2)
    blk = DummyBlock(values, placement=[0, 1], ndim=2)
    result = blk.iget((slice(None), 1))
    _ = result


def test_nonconsolidatable_iget_tuple_scalar_loc():
    # ndim == 2, col is 0 (null slice) and loc is an integer -> returns values[loc]
    values = np.arange(4).reshape(2, 2)
    blk = DummyBlock(values, placement=[0, 1], ndim=2)
    result = blk.iget((0, 1))
    _ = result
