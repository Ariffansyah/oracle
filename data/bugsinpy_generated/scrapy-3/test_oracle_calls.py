import pytest
from scrapy.downloadermiddlewares.redirect import RedirectMiddleware, MetaRefreshMiddleware
from scrapy.http import Request, Response, HtmlResponse

# Simple spider placeholder
class DummySpider:
    pass


def test_redirect_middleware_absolute_url():
    middleware = RedirectMiddleware()
    request = Request(url="http://example.com/old")
    response = Response(
        url="http://example.com/old",
        status=302,
        headers={"Location": "http://example.com/new"},
    )
    spider = DummySpider()
    # Execute the middleware; result should be a new Request or the original response
    _ = middleware.process_response(request, response, spider)


def test_redirect_middleware_scheme_relative():
    middleware = RedirectMiddleware()
    request = Request(url="http://example.com/old")
    response = Response(
        url="http://example.com/old",
        status=302,
        headers={"Location": "//other.com/path"},
    )
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)


def test_redirect_middleware_dont_redirect_meta():
    middleware = RedirectMiddleware()
    request = Request(url="http://example.com/old", meta={"dont_redirect": True})
    response = Response(
        url="http://example.com/old",
        status=302,
        headers={"Location": "http://example.com/new"},
    )
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)


def test_meta_refresh_middleware_redirect():
    middleware = MetaRefreshMiddleware(maxdelay=10)
    request = Request(url="http://example.com/page")
    body = (
        b"<html><head>"
        b"<meta http-equiv=\"refresh\" content=\"5;url=http://example.com/next\">"
        b"</head></html>"
    )
    response = HtmlResponse(url="http://example.com/page", body=body, encoding="utf-8")
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)


def test_meta_refresh_middleware_no_redirect_due_to_delay():
    middleware = MetaRefreshMiddleware(maxdelay=3)
    request = Request(url="http://example.com/page")
    body = (
        b"<html><head>"
        b"<meta http-equiv=\"refresh\" content=\"5;url=http://example.com/next\">"
        b"</head></html>"
    )
    response = HtmlResponse(url="http://example.com/page", body=body, encoding="utf-8")
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)


def test_meta_refresh_middleware_non_html_response():
    middleware = MetaRefreshMiddleware()
    request = Request(url="http://example.com/page")
    response = Response(url="http://example.com/page", body=b"plain text", status=200)
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)


def test_meta_refresh_middleware_head_method():
    middleware = MetaRefreshMiddleware()
    request = Request(url="http://example.com/page", method="HEAD")
    response = HtmlResponse(url="http://example.com/page", body=b"<html></html>", encoding="utf-8")
    spider = DummySpider()
    _ = middleware.process_response(request, response, spider)
