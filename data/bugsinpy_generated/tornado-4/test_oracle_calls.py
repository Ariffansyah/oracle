import asyncio
import os
import tempfile
from pathlib import Path

import pytest
from tornado import httputil, ioloop, web
from tornado.httpserver import HTTPRequest
from tornado.httputil import HTTPServerRequest

# Helper to create a minimal Application for handlers
def make_app():
    return web.Application()

def test_redirect_handler_without_query_arguments():
    app = make_app()
    # Create a request with no query arguments
    request = HTTPServerRequest(method="GET", uri="/test", headers={})
    handler = web.RedirectHandler(app, request)
    # Initialize the handler with a URL template
    handler.initialize("/new/{0}", permanent=False)
    # Call get with a single argument
    handler.get("foo")
    # Verify that the redirect location is correctly formatted
    assert handler.get_status() == 302
    assert handler._headers["Location"] == "/new/foo"

def test_redirect_handler_with_query_arguments():
    app = make_app()
    # Provide query arguments that will be concatenated to the URL
    request = HTTPServerRequest(
        method="GET",
        uri="/test?a=1&b=2",
        headers={},
        query_arguments={"a": [b"1"], "b": [b"2"]},
    )
    handler = web.RedirectHandler(app, request)
    handler.initialize("/new/{0}", permanent=True)
    handler.get("foo")
    # Verify permanent redirect (301) and that query args are appended
    assert handler.get_status() == 301
    # The order of query parameters is not guaranteed; check both parts are present
    location = handler._headers["Location"]
    assert location.startswith("/new/foo?")
    assert "a=1" in location and "b=2" in location

@pytest.mark.asyncio
async def test_static_file_handler_range_not_satisfiable():
    # Create a temporary file of known size (10 bytes)
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.txt"
        file_path.write_bytes(b"0123456789")  # 10 bytes
        # HEAD request with a range start beyond file size
        request = HTTPServerRequest(
            method="HEAD",
            uri="/static/test.txt",
            headers={"Range": "bytes=100-"},
        )
        app = make_app()
        handler = web.StaticFileHandler(app, request)
        # Initialize with the temporary directory as the root
        handler.initialize(tmpdir)
        # Call get with include_body=False to avoid body processing
        await handler.get("test.txt", include_body=False)
        # Expect 416 Range Not Satisfiable
        assert handler.get_status() == 416
        assert handler._headers["Content-Range"] == f"bytes */{handler.get_content_size()}"

@pytest.mark.asyncio
async def test_static_file_handler_negative_start_suffix_range():
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.txt"
        file_path.write_bytes(b"0123456789")  # 10 bytes
        # HEAD request with a suffix range (last 5 bytes)
        request = HTTPServerRequest(
            method="HEAD",
            uri="/static/test.txt",
            headers={"Range": "bytes=-5"},
        )
        app = make_app()
        handler = web.StaticFileHandler(app, request)
        handler.initialize(tmpdir)
        await handler.get("test.txt", include_body=False)
        # After processing, start should be adjusted to 5, end capped to size, resulting in partial content
        assert handler.get_status() == 206
        # Content-Range header should reflect the bytes 5-9 of a 10‑byte file
        assert handler._headers["Content-Range"] == "bytes 5-9/10"

@pytest.mark.asyncio
async def test_static_file_handler_end_capped_to_size():
    with tempfile.TemporaryDirectory() as tmpdir:
        file_path = Path(tmpdir) / "test.txt"
        file_path.write_bytes(b"0123456789")  # 10 bytes
        # HEAD request with an overly large end value
        request = HTTPServerRequest(
            method="HEAD",
            uri="/static/test.txt",
            headers={"Range": "bytes=0-100"},
        )
        app = make_app()
        handler = web.StaticFileHandler(app, request)
        handler.initialize(tmpdir)
        await handler.get("test.txt", include_body=False)
        # The range is satisfiable and end should be capped to the file size, resulting in a full 200 response
        assert handler.get_status() == 200
        # Content-Range header should not be set for a full content response
        assert "Content-Range" not in handler._headers
