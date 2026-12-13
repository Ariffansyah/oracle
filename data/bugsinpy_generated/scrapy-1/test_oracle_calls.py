import re
import warnings

from scrapy.spidermiddlewares.offsite import OffsiteMiddleware
from scrapy.exceptions import URLWarning

class DummySpider:
    def __init__(self, allowed_domains):
        self.allowed_domains = allowed_domains

def test_get_host_regex_no_allowed_domains():
    spider = DummySpider(allowed_domains=None)
    middleware = OffsiteMiddleware()
    regex = middleware.get_host_regex(spider)
    # Should allow all (empty pattern)
    assert regex.pattern == ''

def test_get_host_regex_url_entry_warns():
    spider = DummySpider(allowed_domains=["http://bad.com", "good.com"])
    middleware = OffsiteMiddleware()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        regex = middleware.get_host_regex(spider)
        # One warning of type URLWarning should be emitted
        assert any(isinstance(item.message, URLWarning) for item in w)
    # Only good.com should be present in the compiled regex
    expected = r'^(.*\.)?(good\.com)$'
    assert regex.pattern == expected

def test_get_host_regex_none_filtered():
    spider = DummySpider(allowed_domains=[None, "example.com"])
    middleware = OffsiteMiddleware()
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        regex = middleware.get_host_regex(spider)
        # No warnings should be emitted for None entries
        assert not w
    expected = r'^(.*\.)?(example\.com)$'
    assert regex.pattern == expected

def test_get_host_regex_multiple_domains():
    spider = DummySpider(allowed_domains=["example.com", "sub.example.org"])
    middleware = OffsiteMiddleware()
    regex = middleware.get_host_regex(spider)
    expected = r'^(.*\.)?(example\.com|sub\.example\.org)$'
    assert regex.pattern == expected
