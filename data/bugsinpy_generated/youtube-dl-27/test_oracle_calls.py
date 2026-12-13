import pytest
from youtube_dl.utils import parse_dfxp_time_expr

def test_offset():
    # Simple offset with optional trailing 's'
    parse_dfxp_time_expr('12.34s')
    parse_dfxp_time_expr('12s')


def test_hms_with_dot():
    # Hours:minutes:seconds with a dot fraction – matches both old and new regex
    parse_dfxp_time_expr('01:02:03.5')


def test_hms_with_colon_fraction():
    # Previously accepted colon as fraction separator (e.g., 03:5), now should not match
    parse_dfxp_time_expr('01:02:03:5')


def test_hms_no_fraction():
    # Plain H:M:S without fraction
    parse_dfxp_time_expr('01:02:03')


def test_empty():
    # Empty string should return None without error
    parse_dfxp_time_expr('')
