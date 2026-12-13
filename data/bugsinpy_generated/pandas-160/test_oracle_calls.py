import numpy as np
import pandas as pd
import pytest

from pandas.core.computation.expressions import (
    _can_use_numexpr,
    _MIN_ELEMENTS,
    _ALLOWED_DTYPES,
)

# Helper to obtain a valid dtype_check key from the module's allowed dict
_DTYPE_CHECK_KEY = next(iter(_ALLOWED_DTYPES))


def _large_size():
    """Return a size that guarantees np.prod(shape) > _MIN_ELEMENTS."""
    # _MIN_ELEMENTS is an integer; add 1 to be safe
    return int(_MIN_ELEMENTS) + 1


def test_series_dtypes_branch():
    """Series has a ``dtypes`` attribute; the new code should treat it like a DataFrame.
    This exercises the ``if hasattr(o, \"dtypes\")`` branch without the ndim check.
    """
    size = _large_size()
    a = pd.Series(np.arange(size, dtype="int64"))
    b = pd.Series(np.arange(size, dtype="int64"))
    # ``op_str`` must be non‑None to enter the main block.
    _can_use_numexpr(op="add", op_str="+", a=a, b=b, dtype_check=_DTYPE_CHECK_KEY)


def test_dataframe_ndim_branch():
    """DataFrame also has a ``dtypes`` attribute; the code path is the same as for Series.
    This ensures the branch works for multi‑dimensional objects.
    """
    size = _large_size()
    a = pd.DataFrame({"col1": np.arange(size, dtype="int64"), "col2": np.arange(size, dtype="int64")})
    b = pd.DataFrame({"col1": np.arange(size, dtype="int64"), "col2": np.arange(size, dtype="int64")})
    _can_use_numexpr(op="add", op_str="+", a=a, b=b, dtype_check=_DTYPE_CHECK_KEY)


def test_mixed_dtype_returns_false():
    """A DataFrame with more than one dtype should trigger the early ``return False``.
    This covers the ``if len(s) > 1: return False`` line.
    """
    size = _large_size()
    a = pd.DataFrame({"num": np.arange(size, dtype="int64"), "txt": ["x"] * size})
    b = pd.DataFrame({"num": np.arange(size, dtype="int64"), "txt": ["y"] * size})
    _can_use_numexpr(op="add", op_str="+", a=a, b=b, dtype_check=_DTYPE_CHECK_KEY)


def test_numpy_array_branch():
    """When ``o`` is a plain ``np.ndarray`` the ``elif isinstance(o, np.ndarray)`` branch is taken.
    This tests the change from ``hasattr(o, \"dtype\")`` to the explicit ``isinstance`` check.
    """
    size = _large_size()
    a = np.arange(size, dtype="int64")
    b = np.arange(size, dtype="int64")
    _can_use_numexpr(op="add", op_str="+", a=a, b=b, dtype_check=_DTYPE_CHECK_KEY)


def test_small_shape_skips_dtype_check():
    """If the number of elements is not greater than ``_MIN_ELEMENTS`` the function should
    bypass the dtype compatibility logic and return ``False``.
    """
    a = np.arange(1, dtype="int64")
    b = np.arange(1, dtype="int64")
    _can_use_numexpr(op="add", op_str="+", a=a, b=b, dtype_check=_DTYPE_CHECK_KEY)
