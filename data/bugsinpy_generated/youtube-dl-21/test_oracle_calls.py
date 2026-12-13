import pytest
import youtube_dl.utils as utils

# Test when path is bytes – should return None due to removed bytes handling
def test_urljoin_path_bytes_returns_none():
    base = "https://example.com/dir/"
    path = b"subpage.html"
    result = utils.urljoin(base, path)
    assert result is None

# Test when base is bytes – should return None due to removed bytes handling
def test_urljoin_base_bytes_returns_none():
    base = b"https://example.com/dir/"
    path = "subpage.html"
    result = utils.urljoin(base, path)
    assert result is None

# Test when path is a scheme‑relative URL – should be returned unchanged
def test_urljoin_scheme_relative_path():
    base = "https://example.com/dir/"
    path = "//cdn.example.com/resource.js"
    result = utils.urljoin(base, path)
    assert result == path

# Test when base does not look like a URL – should return None
def test_urljoin_invalid_base_returns_none():
    base = "not-a-url"
    path = "page.html"
    result = utils.urljoin(base, path)
    assert result is None

# Test normal joining of a proper base and relative path
def test_urljoin_normal_join():
    base = "https://example.com/dir/"
    path = "subpage.html"
    result = utils.urljoin(base, path)
    # Expected result uses urllib.parse.urljoin semantics
    expected = utils.compat_urlparse.urljoin(base, path)
    assert result == expected

# Test empty path – should return None
def test_urljoin_empty_path_returns_none():
    base = "https://example.com/dir/"
    path = ""
    result = utils.urljoin(base, path)
    assert result is None
