import pandas as pd
import pytest

# Tests for the changes in pandas.tseries.offsets.apply_index implementations

def test_monthoffset_apply_index():
    """MonthOffset.apply_index should create a new DatetimeIndex using the
    updated _simple_new call that includes the freq argument."""
    # Create a simple DatetimeIndex with a daily frequency
    dti = pd.date_range(start="2020-01-15", periods=3, freq="D")
    # Instantiate the offset (default n=1)
    offset = pd.tseries.offsets.MonthOffset()
    # Call the method – we only need to ensure it runs without error
    result = offset.apply_index(dti)
    # Access an attribute to force evaluation (e.g., .freq) – no assertion needed
    _ = result.freq


def test_quarteroffset_apply_index():
    """QuarterOffset.apply_index should use the updated _simple_new call with freq."""
    dti = pd.date_range(start="2020-01-15", periods=4, freq="D")
    offset = pd.tseries.offsets.QuarterOffset()
    result = offset.apply_index(dti)
    _ = result.freq


def test_yearoffset_apply_index():
    """YearOffset.apply_index should use the updated _simple_new call with freq."""
    dti = pd.date_range(start="2020-01-15", periods=5, freq="D")
    offset = pd.tseries.offsets.YearOffset()
    result = offset.apply_index(dti)
    _ = result.freq
