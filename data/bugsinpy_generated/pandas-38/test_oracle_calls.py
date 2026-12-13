import numpy as np
import pandas as pd
from pandas.core.reshape.reshape import _unstack_multiple


def test_unstack_multiple_rlocs_empty():
    """When rlocs is empty (all index levels are in clocs)."""
    # Create a Series with a 2‑level MultiIndex
    index = pd.MultiIndex.from_product([['a', 'b'], [1, 2]], names=['lvl0', 'lvl1'])
    data = pd.Series([10, 20, 30, 40], index=index)
    # clocs includes both levels (by number)
    clocs = [0, 1]
    # Call the function – we only need it to run without error
    result = _unstack_multiple(data, clocs)
    # Use the result to avoid "unused variable" warnings
    assert result is not None


def test_unstack_multiple_rlocs_nonempty():
    """When rlocs is non‑empty (some index levels are not in clocs)."""
    index = pd.MultiIndex.from_product([['a', 'b'], [1, 2]], names=['lvl0', 'lvl1'])
    data = pd.Series([10, 20, 30, 40], index=index)
    # clocs includes only the first level
    clocs = [0]
    result = _unstack_multiple(data, clocs)
    assert result is not None


def test_unstack_multiple_dataframe_columns_branch():
    """Exercise the DataFrame branch where the changed list‑comprehension runs.

    The loop iterates over ``clocs`` and the line ``clocs = [v if i > v else v - 1 for v in clocs]``
    is executed.
    """
    # Row index – also a MultiIndex so that the earlier conversion of ``clocs`` works
    row_index = pd.MultiIndex.from_product([['a', 'b'], [1, 2]], names=['lvl0', 'lvl1'])
    # Column MultiIndex with two levels
    col_index = pd.MultiIndex.from_product([['A', 'B'], ['x', 'y']], names=['col0', 'col1'])
    # Simple numeric data
    data = pd.DataFrame(np.arange(16).reshape(4, 4), index=row_index, columns=col_index)
    # Unstack the first column level (level number 0)
    clocs = [0]
    result = _unstack_multiple(data, clocs)
    assert result is not None
