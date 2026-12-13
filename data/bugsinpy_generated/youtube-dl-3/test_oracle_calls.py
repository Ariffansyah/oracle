import pytest

# Tests for youtube_dl.utils.unescapeHTML covering the recent regex change

def test_unescapeHTML_none():
    """Pass None to ensure the early‑return path is exercised."""
    from youtube_dl.utils import unescapeHTML
    # The function should return None without raising.
    result = unescapeHTML(None)
    # No assertions; the test harness records the return value.
    _ = result


def test_unescapeHTML_simple_entity():
    """Typical HTML entity that should be transformed regardless of the regex change."""
    from youtube_dl.utils import unescapeHTML
    s = "&amp;"
    result = unescapeHTML(s)
    _ = result


def test_unescapeHTML_entity_with_amp_inside():
    """Entity containing an ampersand inside the name.
    The old regex would not match this pattern, the new one does.
    """
    from youtube_dl.utils import unescapeHTML
    s = "&foo&bar;"
    result = unescapeHTML(s)
    _ = result
