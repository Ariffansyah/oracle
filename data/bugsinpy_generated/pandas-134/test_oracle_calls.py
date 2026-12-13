import datetime
import pandas as pd
from pandas.tseries.holiday import AbstractHolidayCalendar, Holiday


class MyCalendar(AbstractHolidayCalendar):
    """A minimal holiday calendar used for testing the default end_date behavior."""

    rules = [Holiday(name="NewYear", month=1, day=1)]


def test_default_end_date_is_2030():
    """The class attribute ``end_date`` should be the Timestamp for 2030‑12‑31
    after the commit. The default ``holidays`` call (no explicit ``end``) must
    respect this value.
    """
    cal = MyCalendar()
    # Verify the class attribute directly
    expected_end = pd.Timestamp(datetime.datetime(2030, 12, 31))
    assert cal.end_date == expected_end

    # Call ``holidays`` without an explicit ``end`` – it should use the new default
    result = cal.holidays(start="2029-12-30")
    # The result must contain the New Year holiday for 2030‑01‑01
    assert pd.Timestamp("2030-01-01") in result
    # And it must not contain any date beyond the default end_date
    assert all(ts <= expected_end for ts in result)


def test_end_date_is_capped_when_user_provides_later_end():
    """When a user supplies an ``end`` later than the class ``end_date``, the
    calendar should cap the generated holidays at ``end_date`` (2030‑12‑31).
    """
    cal = MyCalendar()
    # Request holidays up to a date well beyond the new end_date
    result = cal.holidays(start="2029-12-30", end="2035-01-01")
    # All returned dates must be on or before the class end_date
    assert all(ts <= cal.end_date for ts in result)
    # The 2030 New Year holiday must still be present
    assert pd.Timestamp("2030-01-01") in result


def test_no_holidays_when_start_is_after_end_date():
    """If the ``start`` argument is after the calendar's ``end_date``, the
    ``holidays`` method should return an empty DatetimeIndex.
    """
    cal = MyCalendar()
    result = cal.holidays(start="2031-01-01")
    # Expect an empty result because the start is beyond the capped end_date
    assert len(result) == 0
