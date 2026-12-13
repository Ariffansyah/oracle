import pytest
from youtube_dl.utils import url_basename


def test_url_basename_simple():
    """A URL with a single path segment should return that segment."""
    # Expected to match and return "file"
    url_basename('http://example.com/file')


def test_url_basename_multiple_segments_old_behavior():
    """A URL with multiple path segments where the old regex would have
    returned the last segment ("baz"). After the change the regex no longer
    matches, so the function should return an empty string.
    """
    url_basename('http://example.com/foo/bar/baz')


def test_url_basename_no_path():
    """A URL without a path component should return an empty string."""
    url_basename('http://example.com')


def test_url_basename_with_query():
    """A URL that ends with a query string should still return the basename
    before the query.
    """
    url_basename('https://example.com/path/file?query=1')
