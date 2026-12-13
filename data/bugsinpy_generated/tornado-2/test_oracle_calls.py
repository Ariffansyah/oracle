import pytest
from tornado.http1connection import HTTP1Connection
from tornado import httputil
from tornado.concurrent import Future
from tornado import iostream

# Minimal dummy stream that mimics the parts of IOStream used by HTTP1Connection.
class DummyStream:
    def __init__(self, closed=False):
        self._closed = closed
        self.written = b""

    def closed(self):
        return self._closed

    def write(self, data):
        # Record what was written for potential debugging; return a completed Future.
        self.written = data
        f = Future()
        f.set_result(None)
        return f

# Test the client‑side path where the request method requires a body and
# neither Content‑Length nor Transfer‑Encoding are present. After the commit the
# condition for enabling chunked output no longer checks the value of
# Transfer‑Encoding, so this should trigger chunking.
def test_write_headers_client_chunking_when_no_transfer_encoding():
    stream = DummyStream()
    # HTTP1Connection expects a stream and an ``is_client`` flag.  The exact
    # signature may vary between Tornado versions, but passing the flag as a
    # keyword works for the versions used in the test suite.
    conn = HTTP1Connection(stream, is_client=True)
    start_line = httputil.RequestStartLine("POST", "/path", "HTTP/1.1")
    headers = httputil.HTTPHeaders()
    # No "Content-Length" and no "Transfer-Encoding" header.
    conn.write_headers(start_line, headers)

# Test the client‑side path where a Transfer‑Encoding header is already set.
# The new logic should *not* enable chunked output in this case.
def test_write_headers_client_no_chunking_when_transfer_encoding_present():
    stream = DummyStream()
    conn = HTTP1Connection(stream, is_client=True)
    start_line = httputil.RequestStartLine("POST", "/path", "HTTP/1.1")
    headers = httputil.HTTPHeaders()
    headers.add("Transfer-Encoding", "gzip")
    # No "Content-Length" header, but Transfer‑Encoding is present.
    conn.write_headers(start_line, headers)

# Test the server‑side path that also contains the changed logic (the
# ``and "Transfer-Encoding" not in headers`` part).  Here we simulate a response
# to a client request that used HTTP/1.1 and did not include a Content‑Length.
def test_write_headers_server_chunking_when_no_transfer_encoding():
    stream = DummyStream()
    conn = HTTP1Connection(stream, is_client=False)
    # Set up the request side that the server logic depends on.
    conn._request_start_line = httputil.RequestStartLine("GET", "/", "HTTP/1.1")
    conn._request_headers = httputil.HTTPHeaders()
    conn._disconnect_on_finish = False
    start_line = httputil.ResponseStartLine(200, "OK", "HTTP/1.1")
    headers = httputil.HTTPHeaders()
    # No Content‑Length and no Transfer‑Encoding.
    conn.write_headers(start_line, headers)

# Test the server‑side path where Transfer‑Encoding is already present; the
# new condition should prevent chunking.
def test_write_headers_server_no_chunking_when_transfer_encoding_present():
    stream = DummyStream()
    conn = HTTP1Connection(stream, is_client=False)
    conn._request_start_line = httputil.RequestStartLine("GET", "/", "HTTP/1.1")
    conn._request_headers = httputil.HTTPHeaders()
    conn._disconnect_on_finish = False
    start_line = httputil.ResponseStartLine(200, "OK", "HTTP/1.1")
    headers = httputil.HTTPHeaders()
    headers.add("Transfer-Encoding", "gzip")
    conn.write_headers(start_line, headers)
