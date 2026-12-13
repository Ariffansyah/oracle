import pytest
from scrapy.crawler import Crawler
from scrapy.settings import Settings
from scrapy.http import Request, Response, HtmlResponse
from scrapy.utils.python import to_native_str
from scrapy.downloadermiddlewares.redirect import RedirectMiddleware, MetaRefreshMiddleware

class DummySpider:
    name = "dummy"
    # No handle_httpstatus_list attribute by default

def _make_crawler(spider_cls=DummySpider):
    settings = Settings()
    # Use minimal settings; defaults are fine for middleware construction
    return Crawler(spider_cls, settings)

def test_redirect_middleware_process_response_301():
    """RedirectMiddleware should process a 301 response and hit the location handling code."""
    crawler = _make_crawler()
    middleware = RedirectMiddleware.from_crawler(crawler)
    spider = DummySpider()
    # Original request
    request = Request(url="http://example.com/start", method="GET")
    # Response with a Location header and status 301 (allowed)
    response = Response(
        url="http://example.com/start",
        status=301,
        headers={"Location": b"/newpath"},
        request=request,
    )
    # Call the method – we only care that it runs without error and returns a Request
    result = middleware.process_response(request, response, spider)
    # Ensure the result is a Request (the redirected request)
    assert isinstance(result, Request)

def test_redirect_middleware_process_response_302():
    """RedirectMiddleware should process a 302 response (different branch) and also hit the location handling code."""
    crawler = _make_crawler()
    middleware = RedirectMiddleware.from_crawler(crawler)
    spider = DummySpider()
    request = Request(url="http://example.com/start", method="GET")
    response = Response(
        url="http://example.com/start",
        status=302,
        headers={"Location": b"http://example.com/other"},
        request=request,
    )
    result = middleware.process_response(request, response, spider)
    assert isinstance(result, Request)

def test_redirect_middleware_dont_redirect_meta():
    """When 'dont_redirect' meta is set, the middleware should return the original response unchanged."""
    crawler = _make_crawler()
    middleware = RedirectMiddleware.from_crawler(crawler)
    spider = DummySpider()
    request = Request(url="http://example.com/start", meta={"dont_redirect": True})
    response = Response(url="http://example.com/start", status=301, headers={"Location": b"/new"}, request=request)
    result = middleware.process_response(request, response, spider)
    # Should be the same response object
    assert result is response

def test_meta_refresh_middleware_process_response():
    """MetaRefreshMiddleware should detect a meta refresh tag and trigger a redirect request."""
    crawler = _make_crawler()
    middleware = MetaRefreshMiddleware.from_crawler(crawler)
    spider = DummySpider()
    request = Request(url="http://example.com/page", method="GET")
    # HTML body with a meta refresh that redirects after 1 second
    body = b'''<html><head><meta http-equiv="refresh" content="1;url=http://example.com/redirect"></head></html>'''
    response = HtmlResponse(url="http://example.com/page", body=body, encoding="utf-8", request=request)
    result = middleware.process_response(request, response, spider)
    # The middleware should return a new Request for the redirected URL
    assert isinstance(result, Request)
    assert result.url == "http://example.com/redirect"

def test_meta_refresh_middleware_no_html_response():
    """If the response is not an HtmlResponse, MetaRefreshMiddleware should return it unchanged."""
    crawler = _make_crawler()
    middleware = MetaRefreshMiddleware.from_crawler(crawler)
    spider = DummySpider()
    request = Request(url="http://example.com/page")
    response = Response(url="http://example.com/page", body=b"plain text", request=request)
    result = middleware.process_response(request, response, spider)
    assert result is response
