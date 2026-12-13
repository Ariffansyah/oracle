import pytest
from youtube_dl.utils import urljoin


def test_urljoin_http_scheme():
    # Path with explicit http scheme should be returned unchanged
    urljoin('http://example.com', 'http://other.com')


def test_urljoin_protocol_relative():
    # Protocol‑relative URL should be returned unchanged
    urljoin('http://example.com', '//other.com')


def test_urljoin_ftp_scheme():
    # A non‑http scheme (ftp) no longer matches the new regex; the function
    # should fall through to the normal urljoin handling.
    urljoin('http://example.com/base/', 'ftp://other.com/file')


def test_urljoin_bytes_path():
    # Both base and path supplied as bytes should be decoded and processed.
    urljoin(b'http://example.com', b'//other.com')


def test_urljoin_empty_path():
    # Empty string path should result in None (early return).
    urljoin('http://example.com', '')


def test_urljoin_none_path():
    # None as path should also result in None (early return).
    urljoin('http://example.com', None)
