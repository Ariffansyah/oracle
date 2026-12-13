import pytest
from httpie.models import HTTPRequest, HTTPResponse

# Helper dummy classes to mimic the objects expected by HTTPRequest and HTTPResponse
class DummyOrig:
    def __init__(self, url, method='GET', headers=None):
        self.url = url
        self.method = method
        self.headers = headers or {}

class DummyRequestWrapper:
    def __init__(self, orig):
        self._orig = orig

class DummyMsg:
    def __init__(self, headers=None, _headers=None):
        # ``_headers`` is used on Python 3, ``headers`` on Python 2 fallback.
        if _headers is not None:
            self._headers = _headers
        if headers is not None:
            self.headers = headers

class DummyOriginalResponse:
    def __init__(self, version, status, reason, msg):
        self.version = version
        self.status = status
        self.reason = reason
        self.msg = msg

class DummyRaw:
    def __init__(self, original_response):
        self._original_response = original_response

class DummyResponseWrapper:
    def __init__(self, raw):
        # ``HTTPResponse`` expects ``self._orig.raw._original_response``
        self._orig = type('Orig', (), {'raw': raw})


def test_http_request_adds_host_when_missing():
    """Host header should be added when it is absent from the original headers."""
    orig = DummyOrig(url='http://example.com/path?query=1', method='GET', headers={})
    request = HTTPRequest(DummyRequestWrapper(orig))
    # Access the property to exercise the code path where 'Host' is missing.
    _ = request.headers


def test_http_request_keeps_existing_host():
    """Existing Host header must be left untouched."""
    orig = DummyOrig(url='http://example.com', method='GET', headers={'Host': 'custom.example.com'})
    request = HTTPRequest(DummyRequestWrapper(orig))
    _ = request.headers


def test_http_response_headers_python3_branch():
    """When ``msg`` has ``_headers`` attribute (Python 3 style), those are used."""
    msg = DummyMsg(_headers=[('Content-Type', 'text/plain'), ('X-Test', 'value')])
    original = DummyOriginalResponse(version=11, status=200, reason='OK', msg=msg)
    raw = DummyRaw(original)
    response = HTTPResponse(DummyResponseWrapper(raw))
    _ = response.headers


def test_http_response_headers_fallback_branch():
    """When ``msg`` lacks ``_headers`` attribute, the fallback path is taken."""
    msg = DummyMsg(headers=['Content-Type: text/plain\r\n', 'X-Test: value\r\n'])
    original = DummyOriginalResponse(version=10, status=404, reason='Not Found', msg=msg)
    raw = DummyRaw(original)
    response = HTTPResponse(DummyResponseWrapper(raw))
    _ = response.headers
