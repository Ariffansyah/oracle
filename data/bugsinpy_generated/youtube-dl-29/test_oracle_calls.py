import pytest
from youtube_dl.utils import unified_strdate


def test_unified_strdate_parsed_format():
    # Date string that matches one of the format expressions (%Y-%m-%d)
    # Expected to produce a non‑None result.
    result = unified_strdate('2020-01-02')
    # The test does not assert; the recording framework will capture the return value.
    _ = result


def test_unified_strdate_rfc2822_fallback():
    # Date string that does not match any custom format but is parsable by email.utils.parsedate_tz
    rfc_date = 'Tue, 02 Jan 2020 12:34:56 +0000'
    result = unified_strdate(rfc_date)
    _ = result


def test_unified_strdate_unparseable_returns_none():
    # Completely unparseable string – both custom parsing and email.utils.parsedate_tz fail.
    # After the commit the function returns compat_str(None) (i.e., 'None' on Python 3).
    result = unified_strdate('not-a-date')
    _ = result
