import pytest
from scrapy.spiders.sitemap import SitemapSpider
from scrapy.http import TextResponse, Request

class DummySpider(SitemapSpider):
    name = "dummy"

def test_parse_sitemap_robots():
    spider = DummySpider()
    body = b"Sitemap: http://example.com/sitemap.xml\n"
    response = TextResponse(url="http://example.com/robots.txt", body=body, encoding="utf-8")
    # Iterate over the generator to exercise the changed line
    for req in spider._parse_sitemap(response):
        # Access attributes to ensure they are evaluated
        _ = req.url
        _ = req.callback
