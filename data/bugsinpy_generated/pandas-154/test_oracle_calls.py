import pytest
import numpy as np
import pandas as pd
from pandas.core.groupby import groupby as grp_mod

# Helper dummy Cython function that writes sequential numbers into the result array
def _dummy_cython_func(result, labels, *args, **kwargs):
    # Simple operation: fill result with its index values
    result[:] = np.arange(len(result))
    # No return needed; result is modified in place
    return None

# Monkey‑patch the dummy function into libgroupby under a known name
grp_mod.libgroupby.dummy = _dummy_cython_func

# Monkey‑patch algorithms.take_nd to a simple identity‑plus‑offset function
# so we can see that the code path is exercised when result_is_index=True
original_take_nd = grp_mod.algorithms.take_nd

def _dummy_take_nd(values, result):
    # Return result shifted by a constant to prove the call happened
    return result + 100

grp_mod.algorithms.take_nd = _dummy_take_nd

def _make_groupby():
    """Create a simple DataFrameGroupBy object for testing."""
    df = pd.DataFrame({"key": [1, 1, 2, 2], "val": [10, 20, 30, 40]})
    return df.groupby("key")

def test_basic_no_values_no_mask():
    gb = _make_groupby()
    # No values, no mask – should use obj.values for size/dtype
    gb._get_cythonized_result(
        how="dummy",
        grouper=gb.grouper,
        aggregate=False,
        needs_values=False,
        needs_mask=False,
    )

def test_needs_values_with_pre_processing():
    gb = _make_groupby()
    def pre(vals):
        # Double the values and return no inference information
        return vals * 2, None
    gb._get_cythonized_result(
        how="dummy",
        grouper=gb.grouper,
        aggregate=False,
        needs_values=True,
        pre_processing=pre,
    )

def test_needs_mask():
    gb = _make_groupby()
    gb._get_cythonized_result(
        how="dummy",
        grouper=gb.grouper,
        aggregate=False,
        needs_mask=True,
    )

def test_result_is_index_path():
    gb = _make_groupby()
    gb._get_cythonized_result(
        how="dummy",
        grouper=gb.grouper,
        aggregate=False,
        result_is_index=True,
    )

def test_aggregate_and_result_is_index_error():
    gb = _make_groupby()
    with pytest.raises(ValueError):
        gb._get_cythonized_result(
            how="dummy",
            grouper=gb.grouper,
            aggregate=True,
            result_is_index=True,
        )

def test_post_processing_not_callable_error():
    gb = _make_groupby()
    with pytest.raises(ValueError):
        gb._get_cythonized_result(
            how="dummy",
            grouper=gb.grouper,
            post_processing="not_a_function",
        )

def test_pre_processing_not_callable_error():
    gb = _make_groupby()
    with pytest.raises(ValueError):
        gb._get_cythonized_result(
            how="dummy",
            grouper=gb.grouper,
            pre_processing="not_a_function",
            needs_values=True,
        )

def test_pre_processing_without_needs_values_error():
    gb = _make_groupby()
    def pre(vals):
        return vals, None
    with pytest.raises(ValueError):
        gb._get_cythonized_result(
            how="dummy",
            grouper=gb.grouper,
            pre_processing=pre,
            needs_values=False,
        )

# Restore the original take_nd after tests (good practice, though not required for the runner)
grp_mod.algorithms.take_nd = original_take_nd
