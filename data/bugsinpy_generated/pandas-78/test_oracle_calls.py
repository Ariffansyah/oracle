import pandas as pd
import numpy as np


def test_reduce_uses_series_constructor():
    """Execute DataFrame._reduce so that the changed line
    ``result = Series(result, index=labels)`` is hit.
    """
    # Simple DataFrame with numeric columns
    df = pd.DataFrame({"a": [1, 2, 3], "b": [4, 5, 6]})
    # Use numpy sum as the reduction operation; it accepts ``axis`` and ``skipna``
    result = df._reduce(np.sum, name="sum", axis=0, skipna=True)
    # Access attributes to force evaluation and record the outcome
    _ = result.index
    _ = result.values


def test_reduce_with_bool_filter_type_and_none_axis():
    """Execute the branch where ``constructor`` is set to ``None`` (axis=None, filter_type='bool').
    This ensures the code path that *does not* use the changed line is also exercised.
    """
    df = pd.DataFrame({"flag": [True, False, True], "value": [1, 2, 3]})
    # ``filter_type='bool'`` and ``axis=None`` trigger ``constructor = None``
    result = df._reduce(np.any, name="any", axis=None, skipna=True, filter_type="bool")
    # Access attributes to record the result
    _ = getattr(result, "index", None)
    _ = getattr(result, "values", None)
