import pytest
import tornado.web
import tornado.httputil
from tornado.websocket import WebSocketHandler

class DummyStream:
    """A minimal stream object that records the value passed to set_nodelay."""

    def __init__(self):
        self.called = False
        self.last_value = None

    def set_nodelay(self, value: bool):
        # Record the call for later inspection.
        self.called = True
        self.last_value = value

class DummyApplication(tornado.web.Application):
    """A thin wrapper around Application that does not load any handlers."""

    def __init__(self):
        super().__init__([])

def make_handler():
    """Create a WebSocketHandler instance with a dummy request and stream.

    The handler is instantiated with a real Application and HTTPServerRequest
    because the base class expects those objects, but we replace the ``stream``
    attribute with ``DummyStream`` so that ``set_nodelay`` can be exercised
    without opening any network connections.
    """
    app = DummyApplication()
    request = tornado.httputil.HTTPServerRequest(method="GET", uri="/ws")
    handler = WebSocketHandler(app, request)
    # Replace the internal stream with our dummy implementation.
    handler.stream = DummyStream()
    return handler

def test_set_nodelay_true():
    handler = make_handler()
    # Call the method under test.
    handler.set_nodelay(True)
    # Verify that the dummy stream received the correct flag.
    assert isinstance(handler.stream, DummyStream)
    assert handler.stream.called is True
    assert handler.stream.last_value is True

def test_set_nodelay_false():
    handler = make_handler()
    handler.set_nodelay(False)
    assert isinstance(handler.stream, DummyStream)
    assert handler.stream.called is True
    assert handler.stream.last_value is False
