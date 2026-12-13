import pandas as pd
from pandas.core.resample import TimeGrouper


def test_timegrouper_get_time_bins_ambiguous_dst():
    """Execute the code path that builds the date_range with the
    ``ambiguous="infer"`` argument.

    The test creates a ``DatetimeIndex`` in a timezone where a DST transition
    occurs at midnight (e.g. ``America/Havana``).  The index is non‑empty so the
    ``date_range`` call inside ``TimeGrouper._get_time_bins`` is exercised.
    The function is called directly; any exception will cause the test to
    fail, otherwise the call succeeds and the harness records the arguments
    and return values.
    """
    # Timezone with a midnight DST transition
    tz = "America/Havana"
    # Choose dates that span the DST change (2021‑11‑01 is a known change)
    idx = pd.date_range(start="2021-10-31", end="2021-11-02", freq="D", tz=tz)

    # Initialise a TimeGrouper with a daily frequency – the other parameters
    # take their defaults, which is sufficient to reach the changed line.
    tg = TimeGrouper(freq="D")

    # Call the private method that contains the modified ``date_range`` call.
    # The returned objects are stored to ensure the call is not optimized away.
    binner, bins, labels = tg._get_time_bins(idx)
    # The variables are intentionally unused; the test's purpose is to invoke
    # the code path, not to assert on its output.
    _ = (binner, bins, labels)
