import pytest
import tornado.ioloop
from tornado.httpclient import AsyncHTTPClient, HTTPClient


def _make_client(loop, cache_entry):
    """Create an AsyncHTTPClient with a custom instance cache.

    Parameters
    ----------
    loop: tornado.ioloop.IOLoop
        The IOLoop to associate with the client.
    cache_entry: object or None
        The value to store in the instance cache for ``loop``.
    """
    # ``force_instance=True`` forces creation of a new client rather than
    # reusing a cached one, which makes the test deterministic.
    client = AsyncHTTPClient(io_loop=loop, force_instance=True)
    # Replace the internal cache with a fresh dict containing the desired entry.
    client._instance_cache = {loop: cache_entry}
    # Ensure the client uses the same loop we passed in.
    client._io_loop = loop
    return client


def test_async_http_client_close_normal():
    loop = tornado.ioloop.IOLoop()
    try:
        client = _make_client(loop, None)  # placeholder, will set to self below
        # Set the cache entry to the client itself (the normal case).
        client._instance_cache[loop] = client
        client.close()
        # After a successful close, the client should be marked closed and the
        # cache entry removed.
        assert client._closed is True
        assert loop not in client._instance_cache
    finally:
        # Ensure the loop is closed even if the test fails.
        loop.close()


def test_async_http_client_close_inconsistent_other_object():
    loop = tornado.ioloop.IOLoop()
    try:
        other = object()
        client = _make_client(loop, other)
        with pytest.raises(RuntimeError) as exc:
            client.close()
        assert "inconsistent AsyncHTTPClient cache" in str(exc.value)
        # The client should not be marked closed when the inconsistency is
        # detected.
        assert client._closed is False
    finally:
        loop.close()


def test_async_http_client_close_inconsistent_none():
    loop = tornado.ioloop.IOLoop()
    try:
        client = _make_client(loop, None)
        with pytest.raises(RuntimeError) as exc:
            client.close()
        assert "inconsistent AsyncHTTPClient cache" in str(exc.value)
        assert client._closed is False
    finally:
        loop.close()


def test_async_http_client_close_idempotent():
    loop = tornado.ioloop.IOLoop()
    try:
        client = _make_client(loop, None)
        client._instance_cache[loop] = client
        client.close()
        # Second call should be a no‑op and must not raise.
        client.close()
        assert client._closed is True
    finally:
        loop.close()


def test_http_client_close_calls_async_and_loop_close():
    loop = tornado.ioloop.IOLoop()
    try:
        async_client = _make_client(loop, None)
        async_client._instance_cache[loop] = async_client
        http_client = HTTPClient()
        # Inject the async client and loop that we control.
        http_client._async_client = async_client
        http_client._io_loop = loop
        # ``close`` should propagate to the async client and the loop.
        http_client.close()
        assert async_client._closed is True
        # The loop is closed; attempting to close it again is safe.
        assert loop._closed  # internal flag indicating the loop is closed
    finally:
        # If the loop wasn't closed for any reason, close it now to avoid
        # resource warnings.
        if not getattr(loop, "_closed", False):
            loop.close()
