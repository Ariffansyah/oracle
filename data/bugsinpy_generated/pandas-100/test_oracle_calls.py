import numpy as np
import pandas as pd


def test_pct_change_freq_none():
    """Call pct_change with freq=None to exercise the mask branch.
    This also uses fill_method=None to bypass fillna logic.
    """
    # DataFrame with a NaN value to ensure the mask logic is hit.
    df = pd.DataFrame({"A": [1.0, np.nan, 3.0, 4.0]}, index=[0, 1, 2, 3])
    # pct_change default periods=1, fill_method=None, freq=None
    result = df.pct_change(periods=1, fill_method=None, freq=None)
    # Access result to avoid unused-variable warnings.
    _ = result.head()


def test_pct_change_with_freq():
    """Call pct_change with a non‑None freq to exercise the path where the mask is not applied.
    The index is a DatetimeIndex so that the freq argument is meaningful.
    """
    rng = pd.date_range(start="2020-01-01", periods=4, freq="D")
    df = pd.DataFrame({"A": [1, 2, 3, 4]}, index=rng)
    # Use a frequency string; this triggers the branch where freq is not None.
    result = df.pct_change(periods=1, freq="D")
    _ = result.head()
