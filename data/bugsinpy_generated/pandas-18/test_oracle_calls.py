import pytest
import pandas as pd
import numpy as np
from pandas.core.window.common import validate_baseindexer_support
from pandas.core.window.base import BaseIndexer


def test_validate_baseindexer_support_whitelisted():
    # Should not raise for a whitelisted function name
    try:
        validate_baseindexer_support("mean")
    except Exception as e:
        pytest.fail(f"Unexpected exception for whitelisted function: {e}")


def test_validate_baseindexer_support_not_whitelisted():
    # Should raise NotImplementedError for a function not in the whitelist (e.g., 'skew')
    with pytest.raises(NotImplementedError) as excinfo:
        validate_baseindexer_support("skew")
    assert "skew is not supported" in str(excinfo.value)


def test_rolling_calc_with_integer_window():
    # Use a simple Series and a numeric window to trigger the non‑BaseIndexer branch
    ser = pd.Series([1, 2, 3, 4, 5])
    # The lambda will be applied via the internal calc function
    result = ser.rolling(window=3, min_periods=2).apply(lambda x: x.mean(), raw=False)
    # Ensure the result has the expected length and type
    assert isinstance(result, pd.Series)
    assert len(result) == len(ser)


def test_rolling_calc_with_baseindexer():
    # Define a minimal BaseIndexer subclass
    class SimpleIndexer(BaseIndexer):
        def get_window_bounds(self, num_values, min_periods, center, closed, step):
            # Fixed window size of 2 (previous value and current)
            start = np.arange(num_values) - 1
            start[start < 0] = 0
            end = np.arange(num_values) + 1
            return start, end

    ser = pd.Series([10, 20, 30, 40, 50])
    # Use the custom indexer; this should hit the BaseIndexer branch
    result = ser.rolling(window=SimpleIndexer(), min_periods=1).apply(lambda x: x.mean(), raw=False)
    assert isinstance(result, pd.Series)
    assert len(result) == len(ser)
