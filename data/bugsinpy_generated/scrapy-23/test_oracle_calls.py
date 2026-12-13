import base64
import pytest
from scrapy.downloadermiddlewares.httpproxy import HttpProxyMiddleware
from scrapy.http import Request


def _make_middleware():
    """Create a HttpProxyMiddleware instance without invoking its __init__.
    The real __init__ expects Scrapy settings; for our isolated tests we only
    need the ``proxies`` attribute which we set manually.
    """
    middleware = HttpProxyMiddleware.__new__(HttpProxyMiddleware)
    # ``proxies`` will be populated by each test as needed.
    middleware.proxies = {}
    return middleware


def test_get_proxy_with_user():
    """Exercise the branch where the proxy URL contains authentication info.
    The commit changed the handling of the ``user_pass`` string, so we call the
    method with a URL that includes a username and password.
    """
    middleware = _make_middleware()
    # URL with user and password – this should trigger the ``if user`` block.
    proxy_url = "http://myuser:mypassword@proxy.example.com:3128"
    # ``orig_type`` is the original scheme of the request (e.g., "http").
    creds, proxy = middleware._get_proxy(proxy_url, "http")
    # The call records the returned ``creds`` (which may be a string or raise)
    # and the constructed proxy URL.
    _ = (creds, proxy)


def test_get_proxy_without_user():
    """Exercise the branch where the proxy URL does **not** contain authentication.
    This ensures the ``else`` path (``creds = None``) is executed.
    """
    middleware = _make_middleware()
    proxy_url = "http://proxy.example.com:3128"
    creds, proxy = middleware._get_proxy(proxy_url, "http")
    _ = (creds, proxy)


def test_set_proxy_with_creds():
    """Call ``_set_proxy`` when credentials are present.
    The commit changed the header concatenation from bytes to string, so we
    provide a string credential and verify that the method runs without error.
    """
    middleware = _make_middleware()
    # Simulate a base64‑encoded credential string.
    middleware.proxies["http"] = ("dGVzdF9jcmVk", "http://proxy.example.com:3128")
    request = Request("http://example.com")
    middleware._set_proxy(request, "http")
    # Access the header to make sure the code path was executed.
    _ = request.headers.get("Proxy-Authorization")


def test_set_proxy_without_creds():
    """Call ``_set_proxy`` when no credentials are configured.
    The method should simply set the ``proxy`` meta key and skip the header.
    """
    middleware = _make_middleware()
    middleware.proxies["http"] = (None, "http://proxy.example.com:3128")
    request = Request("http://example.com")
    middleware._set_proxy(request, "http")
    _ = request.headers.get("Proxy-Authorization")
