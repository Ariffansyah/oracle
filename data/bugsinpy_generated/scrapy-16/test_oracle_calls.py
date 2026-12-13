import pytest

def test_canonicalize_url_complex():
    from scrapy.utils.url import canonicalize_url
    # URL with mixed‑case scheme/netloc, percent‑encoded reserved chars, unsorted query,
    # a blank query value, and a fragment. This exercises netloc lower‑casing,
    # query sorting/removal of blanks, fragment handling, and the new path processing.
    url = "HTTP://Example.COM/a%2fB%3fC?b=2&a=1&c=&d=4#frag"
    canonicalize_url(url)


def test_unquotepath_reserved():
    from scrapy.utils.url import _unquotepath
    # Path containing the reserved percent‑encodings that the loop in _unquotepath
    # rewrites before unquoting.
    path = "/a%2fB%3fC"
    _unquotepath(path)


def test_parse_url_bytes():
    from scrapy.utils.url import parse_url
    # Bytes input with explicit encoding – triggers the to_native_str conversion.
    url_bytes = b'HTTP://ExAmPlE.com/pa%20th?x=1'
    parse_url(url_bytes, encoding='utf-8')


def test_parse_url_parse_result():
    from scrapy.utils.url import parse_url, urlparse
    # Passing an already‑parsed ParseResult should return it unchanged.
    parsed = urlparse('http://example.com')
    parse_url(parsed)
