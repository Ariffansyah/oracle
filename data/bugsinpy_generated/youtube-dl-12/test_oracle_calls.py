import pytest
from youtube_dl.YoutubeDL import YoutubeDL


def test_build_format_filter_string_negation():
    """Exercise the negated string operator branch where the commit changed the lambda.
    The filter spec includes a negation ("!") and should trigger the line:
        op = lambda attr, value: not str_op
    """
    ydl = YoutubeDL()
    # This spec uses the "ext" key with a negation; the value differs from the format dict
    filter_func = ydl._build_format_filter("ext! = mp4")
    # Provide a format where the attribute does NOT match the value – original code would return True
    result = filter_func({"ext": "avi"})
    # The result (True before the fix, False after) is recorded by the test harness
    _ = result


def test_build_format_filter_string_no_negation():
    """Exercise the non‑negated string operator branch (unchanged by the commit)."""
    ydl = YoutubeDL()
    filter_func = ydl._build_format_filter("ext = mp4")
    result = filter_func({"ext": "mp4"})
    _ = result
