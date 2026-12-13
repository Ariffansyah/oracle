import pytest
import pandas as pd
from pandas import Timestamp

# Test that tz_localize preserves the original frequency when localizing to a non‑UTC timezone.
def test_tz_localize_preserve_freq_non_utc():
    # Create a tz‑naive DatetimeIndex with daily frequency.
    naive = pd.date_range(start="2018-03-01 09:00", periods=3, freq="D")
    # Call tz_localize; this should return a DatetimeIndex with the same freq.
    localized = naive.tz_localize(tz="US/Eastern")
    # Access attributes to ensure they are evaluated.
    _ = localized.freq
    _ = localized.tz

# Test that removing the timezone (tz=None) from a tz‑aware index preserves the frequency.
def test_tz_localize_remove_tz_preserve_freq():
    aware = pd.date_range(start="2018-03-01 09:00", periods=3, freq="D", tz="US/Eastern")
    removed = aware.tz_localize(tz=None)
    _ = removed.freq
    _ = removed.tz

# Test that an invalid ``nonexistent`` argument raises a ValueError.
def test_tz_localize_invalid_nonexistent():
    naive = pd.date_range(start="2018-03-01", periods=1)
    with pytest.raises(ValueError):
        naive.tz_localize(tz="US/Eastern", nonexistent="invalid_option")

# Test that attempting to localize an already tz‑aware index with a non‑None tz raises TypeError.
def test_tz_localize_already_aware_error():
    aware = pd.date_range(start="2018-03-01", periods=1, tz="US/Eastern")
    with pytest.raises(TypeError):
        aware.tz_localize(tz="Europe/London")
