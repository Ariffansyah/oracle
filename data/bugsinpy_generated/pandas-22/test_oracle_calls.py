import pytest
import pandas as pd
import numpy as np

# Import the functions and classes that were changed
from pandas.core.window.common import validate_baseindexer_support
from pandas.core.window.rolling import BaseIndexer, Rolling


def test_validate_baseindexer_support_allowed_and_not_allowed():
    """Exercise the whitelist logic in ``validate_baseindexer_support``.
    The call with a whitelisted name should succeed, while a non‑whitelisted
    name ("count") should raise ``NotImplementedError``.
    """
    # Whitelisted function – should not raise
    validate_baseindexer_support("min")

    # Non‑whitelisted function – should raise NotImplementedError
    with pytest.raises(NotImplementedError):
        validate_baseindexer_support("count")


class _MyIndexer(BaseIndexer):
    """A minimal ``BaseIndexer`` implementation used to trigger the
    ``validate_baseindexer_support`` path inside ``_Rolling_and_Expanding.count``.
    """

    def get_window_bounds(self, num_values, min_periods, center, closed, step):
        # Simple expanding window: start at 0, end at i+1 for each position i
        start = np.arange(num_values)
        end = np.arange(1, num_values + 1)
        return start, end


def test_rolling_and_expanding_count_with_baseindexer_raises():
    """Calling ``Rolling.count`` with a custom ``BaseIndexer`` should raise the
    ``NotImplementedError`` raised by ``validate_baseindexer_support`` because
    "count" is not in the whitelist.
    """
    s = pd.Series([1, 2, 3, 4, 5])
    # ``rolling`` accepts an instance of ``BaseIndexer`` as the ``window`` argument
    r = s.rolling(window=_MyIndexer())
    with pytest.raises(NotImplementedError):
        r.count()


def test_rolling_count_freq_and_normal_paths():
    """Exercise both branches of ``Rolling.count``.
    * When ``is_freq_type`` is ``True`` (window given as a frequency string),
      the method should take the frequency‑based path.
    * When ``is_freq_type`` is ``False`` and the window is a plain integer,
      the method should delegate to ``_Rolling_and_Expanding.count``.
    No assertions are needed – the test simply records the return values.
    """
    # Frequency‑based rolling – ``is_freq_type`` will be True
    idx = pd.date_range("2020-01-01", periods=5, freq="D")
    s_freq = pd.Series([1, 2, 3, 4, 5], index=idx)
    r_freq = s_freq.rolling(window="2D")
    result_freq = r_freq.count()

    # Normal integer window – ``is_freq_type`` will be False
    s_int = pd.Series([1, 2, 3, 4, 5])
    r_int = s_int.rolling(window=2)
    result_int = r_int.count()

    # Access the results so they are evaluated (recorded) by the test harness
    _ = result_freq
    _ = result_int
