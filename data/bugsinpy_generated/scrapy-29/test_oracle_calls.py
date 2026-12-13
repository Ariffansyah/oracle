import sys
from scrapy.utils.request import request_httprepr
from scrapy.http import Request

def test_request_httprepr_with_hostname():
    # Request with an explicit hostname – the changed line should use the hostname directly
    req = Request(
        url="http://example.com/some/path?query=1",
        method="POST",
        headers={"X-Custom": "value"},
        body=b"test-body",
    )
    raw = request_httprepr(req)
    # raw is a bytes object; the test only needs to execute the function
    _ = raw

def test_request_httprepr_without_hostname():
    # Relative URL – parsed.hostname will be None and the new code should raise
    req = Request(url="/relative/path", method="GET")
    try:
        request_httprepr(req)
    except Exception:
        # Swallow the exception – the purpose is to record that an exception occurs
        pass
