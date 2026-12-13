import pytest

from tornado.http1connection import HTTP1Connection


class DummyParams:
    def __init__(self, no_keep_alive=False):
        self.no_keep_alive = no_keep_alive


def make_connection(no_keep_alive=False):
    """Create an HTTP1Connection instance without invoking its real __init__.
    Only the ``params`` attribute is needed for the ``_can_keep_alive`` method.
    """
    conn = HTTP1Connection.__new__(HTTP1Connection)
    conn.params = DummyParams(no_keep_alive)
    return conn


def test_can_keep_alive_http11_without_connection_header():
    """When the request is HTTP/1.1 and there is no ``Connection`` header,
    ``_can_keep_alive`` should return ``True`` (the default for HTTP/1.1).
    """
    conn = make_connection()
    start_line = type("StartLine", (), {"version": "HTTP/1.1", "method": "GET"})()
    headers = {}
    assert conn._can_keep_alive(start_line, headers) is True


def test_can_keep_alive_content_length_and_keep_alive_header():
    """When the request is not HTTP/1.1 but has a ``Content-Length`` header,
    the method should look at the ``Connection`` header and return ``True``
    only if it is ``keep-alive``.
    """
    conn = make_connection()
    start_line = type("StartLine", (), {"version": "HTTP/1.0", "method": "GET"})()
    headers = {"Content-Length": "123", "Connection": "keep-alive"}
    assert conn._can_keep_alive(start_line, headers) is True


def test_can_keep_alive_missing_method_attribute_raises():
    """The new code accesses ``start_line.method`` directly. If the attribute is
    missing an ``AttributeError`` should be raised – this is the behavioural
    change introduced by the commit.
    """
    conn = make_connection()
    # ``method`` attribute is deliberately omitted.
    start_line = type("StartLine", (), {"version": "HTTP/1.0"})()
    headers = {"Transfer-Encoding": "chunked", "Connection": "keep-alive"}
    with pytest.raises(AttributeError):
        conn._can_keep_alive(start_line, headers)


def test_can_keep_alive_no_keep_alive_flag():
    """If the ``no_keep_alive`` flag is set on ``params``, the method must always
    return ``False`` regardless of other header values.
    """
    conn = make_connection(no_keep_alive=True)
    start_line = type("StartLine", (), {"version": "HTTP/1.1", "method": "GET"})()
    headers = {"Connection": "keep-alive"}
    assert conn._can_keep_alive(start_line, headers) is False
