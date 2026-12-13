import pandas as pd
import pytest

# Helper to create a simple time series with a datetime index
def _create_time_series(freq: str = "D"):
    dates = pd.date_range(start="2021-01-01", periods=5, freq=freq)
    data = [1, 2, 3, 4, 5]
    return pd.Series(data, index=dates)


def test_corr_freq_window_default_other():
    """Rolling.corr with a frequency based window and default ``other``.
    This exercises the path where ``self.is_freq_type`` is ``True`` and ``other``
    is ``None`` – the line that changed from a conditional to an unconditional
    call to ``_get_window``.
    """
    s = _create_time_series()
    # ``window='2D'`` creates a Rolling object with ``is_freq_type == True``
    rolling = s.rolling(window="2D")
    # Call corr without providing ``other``; it should use ``self._selected_obj``
    result = rolling.corr()
    # The result is recorded; no assertions are required.
    _ = result


def test_corr_freq_window_provided_other():
    """Rolling.corr with a frequency based window and an explicit ``other`` Series.
    This also hits the changed line while ``other`` is supplied.
    """
    s1 = _create_time_series()
    s2 = _create_time_series()
    rolling = s1.rolling(window="2D")
    result = rolling.corr(other=s2)
    _ = result


def test_corr_int_window_default_other():
    """Rolling.corr with an integer window (non‑frequency) and default ``other``.
    This ensures the code path where ``self.is_freq_type`` is ``False`` is also
    exercised.
    """
    s = pd.Series([10, 20, 30, 40, 50])
    rolling = s.rolling(window=3)
    result = rolling.corr()
    _ = result
