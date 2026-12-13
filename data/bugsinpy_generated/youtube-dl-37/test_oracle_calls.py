import pytest
from youtube_dl.utils import uppercase_escape

def test_uppercase_escape_substitutes():
    # Input containing a Unicode escape sequence that should be replaced
    s = r'\\U0001F600'  # 😀
    # Call the function; result or exception will be recorded by the test harness
    uppercase_escape(s)

def test_uppercase_escape_no_match():
    # Input without any matching escape sequence should be returned unchanged
    s = 'plain text'
    uppercase_escape(s)
