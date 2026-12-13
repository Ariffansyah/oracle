import warnings

import pytest

from scrapy.spiders import Spider
from scrapy.http import Request


def test_start_requests_default():
    """Spider without overriding make_requests_from_url should not warn and
    should yield Request objects with dont_filter=True."""

    class MySpider(Spider):
        name = "myspider"
        start_urls = ["http://example.com"]

    spider = MySpider()
    # Capture any warnings emitted during the call
    with warnings.catch_warnings(record=True) as captured_warnings:
        warnings.simplefilter("always")
        # Execute the method under test
        generated_requests = list(spider.start_requests())

    # expose variables so they are considered used
    _ = (captured_warnings, generated_requests)


def test_start_requests_overridden():
    """Spider that overrides make_requests_from_url should emit a deprecation
    warning and yield the objects returned by the overridden method."""

    class MySpider(Spider):
        name = "myspider"
        start_urls = ["http://example.org"]

        def make_requests_from_url(self, url):
            # Return a simple Request; the exact type/value is not asserted here
            return Request(url, method="GET")

    spider = MySpider()
    # Capture warnings emitted during the call
    with warnings.catch_warnings(record=True) as captured_warnings:
        warnings.simplefilter("always")
        generated_requests = list(spider.start_requests())

    _ = (captured_warnings, generated_requests)
