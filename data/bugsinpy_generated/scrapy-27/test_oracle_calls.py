import pytest
from scrapy.settings import Settings
from scrapy.http import Request, Response, HtmlResponse
from scrapy.downloadermiddlewares.redirect import RedirectMiddleware, MetaRefreshMiddleware

# Helper to create a minimal spider object
def make_spider(**attrs):
    return type('Spider', (), attrs)()

def test_redirect_early_return_due_to_dont_redirect():
    middleware = RedirectMiddleware(Settings())
    request = Request(url='http://example.com', meta={'dont_redirect': True})
    response = Response(url='http://example.com', status=200)
    spider = make_spider()
    # Should return the original response without further processing
    middleware.process_response(request, response, spider)

def test_redirect_early_return_due_to_spider_handle_status():
    middleware = RedirectMiddleware(Settings())
    request = Request(url='http://example.com')
    response = Response(url='http://example.com', status=404)
    spider = make_spider(handle_httpstatus_list=[404])
    middleware.process_response(request, response, spider)

def test_redirect_head_with_location():
    middleware = RedirectMiddleware(Settings())
    request = Request(url='http://example.com', method='HEAD')
    response = Response(
        url='http://example.com',
        status=301,
        headers={'Location': b'http://example.com/redirect'}
    )
    spider = make_spider()
    middleware.process_response(request, response, spider)

def test_redirect_get_302_with_location():
    middleware = RedirectMiddleware(Settings())
    request = Request(url='http://example.com')
    response = Response(
        url='http://example.com',
        status=302,
        headers={'Location': b'http://example.com/redirect'}
    )
    spider = make_spider()
    middleware.process_response(request, response, spider)

def test_redirect_get_301_with_location():
    middleware = RedirectMiddleware(Settings())
    request = Request(url='http://example.com')
    response = Response(
        url='http://example.com',
        status=301,
        headers={'Location': b'http://example.com/redirect'}
    )
    spider = make_spider()
    middleware.process_response(request, response, spider)

def test_meta_refresh_redirect():
    middleware = MetaRefreshMiddleware(Settings())
    request = Request(url='http://example.com')
    body = b'''<html><head>
        <meta http-equiv="refresh" content="1;url=http://example.com/next">
        </head></html>'''
    response = HtmlResponse(url='http://example.com', body=body, encoding='utf-8')
    spider = make_spider()
    middleware.process_response(request, response, spider)

def test_meta_refresh_no_redirect_due_to_dont_redirect():
    middleware = MetaRefreshMiddleware(Settings())
    request = Request(url='http://example.com', meta={'dont_redirect': True})
    body = b'''<html><head>
        <meta http-equiv="refresh" content="1;url=http://example.com/next">
        </head></html>'''
    response = HtmlResponse(url='http://example.com', body=body, encoding='utf-8')
    spider = make_spider()
    middleware.process_response(request, response, spider)
