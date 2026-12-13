import warnings
import pandas as pd
import pytest

# Helper to obtain a DatetimeArray instance
def make_datetime_array(tz=None):
    # Create a simple date range of two days
    idx = pd.date_range(start="2021-01-01", periods=2, tz=tz)
    return idx.array

def test_to_period_default_frequency():
    """Call to_period without explicit freq to exercise the default‑frequency branch."""
    arr = make_datetime_array()
    # This should succeed and return a PeriodArray
    result = arr.to_period()
    # Access an attribute to ensure the object is materialised
    _ = result.dtype

def test_to_period_unknown_frequency_string():
    """Call to_period with a frequency string that get_period_alias cannot resolve.
    In the pre‑commit code this was handled via libfrequencies._base_and_stride;
    after the commit it falls through to None, which may raise.
    """
    arr = make_datetime_array()
    # The string "2D" is not a known period alias and triggers the changed path.
    # We do not assert; any exception/value is recorded by the test harness.
    result = arr.to_period("2D")
    # Access an attribute to force any lazy evaluation.
    _ = getattr(result, "freq", None)

def test_to_period_with_timezone_warning():
    """Call to_period on a timezone‑aware array to trigger the UserWarning about dropping tz info."""
    arr = make_datetime_array(tz="UTC")
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        result = arr.to_period()
        # Ensure the warning was emitted
        assert any(item.category is UserWarning for item in w)
    # Access result to ensure it was created
    _ = result.dtype
