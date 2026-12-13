import numpy as np
import pandas as pd
import pytest
from pandas.core.window import _Window


def test_prep_values_inf_to_nan():
    """Values containing infinities should be converted to NaN.
    This exercises the line that was changed in the commit.
    """
    # Series with positive and negative infinities and a regular NaN
    series = pd.Series([1.0, np.inf, -np.inf, np.nan, 5.0], dtype="float64")
    # Create a _Window instance – only the selected object and window type are needed
    win = _Window(series, window=2)
    # Call the method under test
    result = win._prep_values()

    # Result must be a NumPy array
    assert isinstance(result, np.ndarray)
    # Infinities should become NaN
    assert np.isnan(result[1]), "positive infinity was not converted to NaN"
    assert np.isnan(result[2]), "negative infinity was not converted to NaN"
    # Existing NaN stays NaN
    assert np.isnan(result[3]), "original NaN should remain NaN"
    # Other values stay the same
    assert result[0] == 1.0
    assert result[4] == 5.0


def test_prep_values_no_inf():
    """When no infinities are present the array should be returned unchanged
    (aside from dtype coercion). This still runs the changed line but does nothing.
    """
    # Integer series – will be coerced to float64 by the earlier logic
    series = pd.Series([0, 1, 2, 3], dtype="int64")
    win = _Window(series, window=2)
    result = win._prep_values()

    # Ensure dtype conversion to float64 happened
    assert result.dtype == np.float64
    # Verify the numeric values are preserved
    np.testing.assert_array_equal(result, np.array([0.0, 1.0, 2.0, 3.0]))
