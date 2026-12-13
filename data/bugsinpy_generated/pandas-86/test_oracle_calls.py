import pytest
import pandas as pd
from pandas.core.reshape.pivot import pivot


def test_pivot_columns_none_values_none():
    """Execute the path where ``columns`` is None and ``values`` is None.
    The original implementation raised a TypeError; the new code proceeds
    to ``set_index`` which will raise a KeyError because ``None`` is not a
    column name.  We capture the exception to record the behaviour.
    """
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4]})
    # ``columns`` is None, ``values`` is None, ``index`` is provided to hit the
    # ``cols = [index, columns]`` branch.
    with pytest.raises(Exception) as excinfo:
        pivot(df, index="A", columns=None, values=None)
    # The exception is recorded; no further assertions needed.
    _ = excinfo  # silence unused variable warning


def test_pivot_values_list_like_branch():
    """Execute the branch where ``values`` is list‑like (but not a tuple).
    This should take the ``is_list_like`` path and construct a DataFrame via
    ``_constructor``.
    """
    df = pd.DataFrame(
        {
            "idx": [0, 1, 0, 1],
            "col": ["X", "X", "Y", "Y"],
            "val1": [10, 20, 30, 40],
            "val2": [100, 200, 300, 400],
        }
    )
    # ``values`` is a list, triggering the list‑like branch.
    result = pivot(df, index="idx", columns="col", values=["val1", "val2"])
    # Record the result; no assertions.
    _ = result


def test_pivot_values_scalar_branch():
    """Execute the branch where ``values`` is a scalar (single column name).
    This follows the ``else`` path and uses ``_constructor_sliced``.
    """
    df = pd.DataFrame(
        {
            "idx": [0, 1, 0, 1],
            "col": ["A", "A", "B", "B"],
            "val": [5, 6, 7, 8],
        }
    )
    result = pivot(df, index="idx", columns="col", values="val")
    _ = result


def test_pivot_values_tuple_branch():
    """Execute the branch where ``values`` is a tuple.
    Tuples are excluded from the list‑like check, so this also follows the
    ``else`` path.
    """
    df = pd.DataFrame(
        {
            "idx": [0, 1, 0, 1],
            "col": ["M", "M", "N", "N"],
            "v1": [11, 12, 13, 14],
            "v2": [21, 22, 23, 24],
        }
    )
    result = pivot(df, index="idx", columns="col", values=("v1", "v2"))
    _ = result
