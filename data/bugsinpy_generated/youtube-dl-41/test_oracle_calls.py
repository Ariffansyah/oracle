import sys
import datetime
import email.utils
import re

# Import the function to be tested from the project package
from youtube_dl.utils import unified_strdate

# Each test calls the function with inputs that exercise the lines changed in the commit.
# No assertions are used; the test passes if the function returns without raising.

def test_unified_strdate_comma_replacement():
    # Input contains a comma; the replace call is exercised.
    # After replacement the string should be parsable using one of the known formats.
    unified_strdate('Jan 01, 2020')


def test_unified_strdate_timezone_simple():
    # Simple timezone offset that matches the new regex but not the old one.
    # The regex should strip the "+01" suffix before parsing.
    unified_strdate('2020-01-01+01')


def test_unified_strdate_timezone_extended():
    # Extended timezone offset with multiple colon‑separated parts.
    # The new regex strips the whole suffix, the old regex would have left it untouched.
    unified_strdate('2020-01-01+01:02:03')


def test_unified_strdate_timezone_standard():
    # Standard timezone offset that matches both the old and new regexes.
    unified_strdate('2020-01-01+01:00')


def test_unified_strdate_fallback_parsedate():
    # A date string that does not match any of the explicit formats, forcing the
    # fallback to ``email.utils.parsedate_tz``.
    unified_strdate('Wed, 02 Oct 2002 13:00:00 GMT')
