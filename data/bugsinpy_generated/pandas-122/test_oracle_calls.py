import numpy as np
import pandas as pd
from pandas.core.internals.managers import BlockManager
from pandas.core.internals.blocks import Block


def test_blockmanager_equals_canonicalize():
    # Create a simple index and column layout with three columns.
    index = pd.Index([0, 1])
    columns = pd.Index(["c0", "c1", "c2"])

    # Block with dtype int64 at column position 0 (mgr_locs = [0])
    int_vals = np.array([[1, 2], [3, 4]], dtype="int64")
    block_int = Block(int_vals, placement=[0], ndim=2)

    # Block with dtype float64 at column position 2 (mgr_locs = [2])
    float_vals = np.array([[1.0, 2.0], [3.0, 4.0]], dtype="float64")
    block_float = Block(float_vals, placement=[2], ndim=2)

    # Dummy object block at column position 1 to fill the gap.
    obj_vals = np.empty((2, 1), dtype=object)
    block_obj = Block(obj_vals, placement=[1], ndim=2)

    # Two managers with the same blocks but in different order.
    mgr1 = BlockManager([block_int, block_float, block_obj], axes=[index, columns])
    mgr2 = BlockManager([block_float, block_int, block_obj], axes=[index, columns])

    # Call the method whose canonicalization logic changed.
    # The return value (True/False) will be recorded by the test harness.
    _ = mgr1.equals(mgr2)
