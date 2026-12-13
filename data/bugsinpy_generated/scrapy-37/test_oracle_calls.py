import pytest

from scrapy.http.request import Request


def test_url_with_scheme_without_slashes():
    """A URL that contains a scheme but not the ``://`` pattern (e.g. ``mailto``).
    After the commit the ``Request`` constructor should accept it without raising
    ``ValueError`` because the new check only looks for a ``:`` character.
    Before the commit this would raise, so the recorded outcome will differ.
    """
    # No exception is expected after the change.
    req = Request('mailto:user@example.com')
    # The stored URL is the escaped version; for this simple case it stays the same.
    assert req.url == 'mailto:user@example.com'


def test_url_missing_scheme_raises():
    """A URL without any scheme should raise ``ValueError`` both before and after the change.
    This exercises the branch where the ``if ':' not in self._url`` condition is true.
    """
    with pytest.raises(ValueError):
        Request('example.com')


def test_url_non_string_raises():
    """Passing a non‑string URL should raise ``TypeError`` regardless of the commit.
    This ensures the type‑checking part of ``_set_url`` is exercised.
    """
    with pytest.raises(TypeError):
        Request(123)
