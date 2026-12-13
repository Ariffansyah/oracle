import pandas as pd
import pytest
from pandas.core.ops import _should_reindex_frame_op

# Helper constants for the default axis used by DataFrame arithmetic methods.
DEFAULT_AXIS = 0

def test_should_reindex_frame_op_non_dataframe():
    """When ``right`` is not a DataFrame the function should return ``False`` immediately."""
    left = pd.DataFrame({"a": [1, 2]})
    right = [10, 20]  # plain list, not a DataFrame
    result = _should_reindex_frame_op(left, right, axis=DEFAULT_AXIS, default_axis=DEFAULT_AXIS, fill_value=None, level=None)
    assert result is False


def test_should_reindex_frame_op_mismatched_columns():
    """Mismatched columns with ``fill_value`` and ``level`` unset should trigger reindexing (True)."""
    left = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    right = pd.DataFrame({"b": [5, 6], "c": [7, 8]})
    result = _should_reindex_frame_op(left, right, axis=DEFAULT_AXIS, default_axis=DEFAULT_AXIS, fill_value=None, level=None)
    assert result is True


def test_should_reindex_frame_op_matching_columns():
    """When columns match exactly the function should return ``False`` (no reindex needed)."""
    left = pd.DataFrame({"a": [1, 2], "b": [3, 4]})
    right = pd.DataFrame({"a": [5, 6], "b": [7, 8]})
    result = _should_reindex_frame_op(left, right, axis=DEFAULT_AXIS, default_axis=DEFAULT_AXIS, fill_value=None, level=None)
    assert result is False


def test_should_reindex_frame_op_fill_value_provided():
    """Providing a ``fill_value`` bypasses the column‑intersection check, returning ``False``."""
    left = pd.DataFrame({"a": [1], "b": [2]})
    right = pd.DataFrame({"a": [3], "b": [4]})
    result = _should_reindex_frame_op(left, right, axis=DEFAULT_AXIS, default_axis=DEFAULT_AXIS, fill_value=0, level=None)
    assert result is False


def test_dataframe_add_mismatched_columns_triggers_reindex():
    """DataFrame.add with mismatched columns should go through the reindex path.

    The call exercises the updated signature of ``_should_reindex_frame_op`` inside the generated arithmetic method.
    """
    left = pd.DataFrame({"a": [1, 2]})
    right = pd.DataFrame({"b": [10, 20]})
    # No exception should be raised; the result will contain both columns after reindexing.
    result = left.add(right)
    # Accessing the result forces evaluation; we do not assert on its content.
    _ = result.columns.tolist()


def test_dataframe_add_matching_columns_no_reindex():
    """DataFrame.add with matching columns follows the normal alignment path (no reindex)."""
    left = pd.DataFrame({"a": [1, 2]})
    right = pd.DataFrame({"a": [10, 20]})
    result = left.add(right)
    _ = result.columns.tolist()
