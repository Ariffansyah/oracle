import datetime, calendar
import pytest

from youtube_dl.utils import unified_timestamp


def test_unified_timestamp_none():
    assert unified_timestamp(None) is None


def test_unified_timestamp_am():
    # 1:00 AM should be interpreted as 01:00 UTC
    date_str = "2020-01-02 01:00 AM"
    ts = unified_timestamp(date_str)
    expected = calendar.timegm(datetime.datetime(2020, 1, 2, 1, 0, tzinfo=datetime.timezone.utc).timetuple())
    assert ts == expected


def test_unified_timestamp_pm():
    # 1:00 PM should become 13:00 UTC after the PM delta is applied
    date_str = "2020-01-02 01:00 PM"
    ts = unified_timestamp(date_str)
    expected = calendar.timegm(datetime.datetime(2020, 1, 2, 13, 0, tzinfo=datetime.timezone.utc).timetuple())
    assert ts == expected


def test_unified_timestamp_fallback():
    # This format is not covered by the internal date_formats list, so it falls back to email.utils.parsedate_tz
    date_str = "Fri, 02 Jan 2020 13:45:00 +0000"
    ts = unified_timestamp(date_str)
    # Expected timestamp using the same RFC 2822 date
    dt = datetime.datetime(2020, 1, 2, 13, 45, tzinfo=datetime.timezone.utc)
    expected = calendar.timegm(dt.timetuple())
    assert ts == expected
