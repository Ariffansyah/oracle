import pytest
import types
from tornado.http1connection import HTTP1Connection


def make_connection(is_client=True):
    """Create a minimal HTTP1Connection instance with stubbed methods.

    The real HTTP1Connection expects a stream and other arguments, but for the
    purpose of exercising ``_read_body`` we only need the attributes accessed
    by that method: ``is_client`` and ``_max_body_size``.  We also replace the
    three body‑reading helpers with simple functions that return a recognizable
    value so the test can verify which branch was taken.
    """
    # Bypass __init__ – we only need a plain instance.
    conn = object.__new__(HTTP1Connection)
    conn.is_client = is_client
    conn._max_body_size = 10 ** 6

    # Stub implementations that return a tuple identifying the call.
    def _read_fixed_body(self, length, delegate):
        return ("fixed", length, delegate)

    def _read_chunked_body(self, delegate):
        return ("chunked", delegate)

    def _read_body_until_close(self, delegate):
        return ("until_close", delegate)

    # Bind the stubs to the instance.
    conn._read_fixed_body = types.MethodType(_read_fixed_body, conn)
    conn._read_chunked_body = types.MethodType(_read_chunked_body, conn)
    conn._read_body_until_close = types.MethodType(_read_body_until_close, conn)
    return conn


def test_transfer_encoding_mixed_case_not_client():
    """When ``Transfer-Encoding`` is capitalised ("Chunked") the new code does *not*
    treat it as chunked.  With ``is_client`` False the method should fall through
    and return ``None``.
    """
    conn = make_connection(is_client=False)
    headers = {"Transfer-Encoding": "Chunked"}
    result = conn._read_body(200, headers, delegate=None)
    assert result is None


def test_transfer_encoding_lowercase_not_client():
    """Lower‑case ``chunked`` still matches the new condition, causing the
    ``_read_chunked_body`` stub to be invoked.
    """
    conn = make_connection(is_client=False)
    headers = {"Transfer-Encoding": "chunked"}
    delegate = object()
    result = conn._read_body(200, headers, delegate=delegate)
    assert result == ("chunked", delegate)


def test_transfer_encoding_mixed_case_client_fallback():
    """With ``is_client`` True the fallback path ``_read_body_until_close`` is taken
    when the header value is not the exact lower‑case string.
    """
    conn = make_connection(is_client=True)
    headers = {"Transfer-Encoding": "Chunked"}
    delegate = object()
    result = conn._read_body(200, headers, delegate=delegate)
    assert result == ("until_close", delegate)
