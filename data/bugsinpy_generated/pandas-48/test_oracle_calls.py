import pandas as pd
import numpy as np
import pytest


def test_cython_agg_blocks_typeerror_propagates():
    """Ensure that a TypeError raised inside the extension block handling
    propagates (was previously caught together with ValueError)."""
    # Create a DataFrame with an ExtensionArray column (nullable integer)
    df = pd.DataFrame({
        "group": ["a", "a", "b", "b"],
        "val": pd.Series([1, 2, 3, 4], dtype="Int64"),
    })

    # Perform a groupby – this gives us a DataFrameGroupBy instance.
    grp = df.groupby("group")

    # Monkey‑patch the IntegerArray._from_sequence method to raise TypeError.
    # This forces the code path inside DataFrameGroupBy._cython_agg_blocks
    # where the exception handling was changed.
    from pandas.arrays import IntegerArray

    original_from_sequence = IntegerArray._from_sequence

    def _raise_type_error(seq, dtype=None):  # pragma: no cover
        raise TypeError("forced TypeError for testing")

    # Replace the method (as a staticmethod to match the original signature).
    IntegerArray._from_sequence = staticmethod(_raise_type_error)

    try:
        # The aggregation method "sum" will trigger the extension‑block logic.
        # With the patched method, a TypeError should escape the function.
        with pytest.raises(TypeError):
            # _cython_agg_blocks is an internal method; we call it directly.
            grp._cython_agg_blocks(how="sum")
    finally:
        # Restore the original method to avoid side effects for other tests.
        IntegerArray._from_sequence = original_from_sequence
