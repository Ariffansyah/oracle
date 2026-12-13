import urllib.parse
import pytest
from scrapy.utils.url import _safe_ParseResult

def test_safe_parse_result_normal():
    parts = urllib.parse.urlparse("http://example.com/path;params?query=1#frag")
    _safe_ParseResult(parts)

def test_safe_parse_result_unicode():
    parts = urllib.parse.urlparse("http://bücher.com/路径;param?查询=值#片段")
    _safe_ParseResult(parts)

def test_safe_parse_result_invalid_empty_label():
    parts = urllib.parse.urlparse("http://.example.com")
    _safe_ParseResult(parts)

def test_safe_parse_result_invalid_long_label():
    long_label = "a" * 64
    url = f"http://{long_label}.com"
    parts = urllib.parse.urlparse(url)
    _safe_ParseResult(parts)
