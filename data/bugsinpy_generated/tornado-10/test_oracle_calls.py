import pytest
import types
from tornado.web import RequestHandler
from tornado.websocket import WebSocketHandler, WebSocketProtocol, WebSocketClientConnection
from tornado.concurrent import Future

# ---------- Helpers for RequestHandler ----------
class DummyConnection:
    def __init__(self):
        self.closed = False
        self.callback = None
    def set_close_callback(self, cb):
        self.callback = cb

class DummyRequest:
    def __init__(self, method="GET"):
        self.method = method
        self.connection = DummyConnection()
        self.finished = False
    def finish(self):
        self.finished = True

class TestHandler(RequestHandler):
    def __init__(self, request):
        # Bypass RequestHandler.__init__ which expects an Application
        self.request = request
        self._finished = False
        self._headers_written = False
        self._status_code = 200
        self._headers = {}
        self._write_buffer = []
        self.ui = "ui-object"
        # placeholders for methods that RequestHandler expects
        self._log = lambda: None
        self.on_finish = lambda: None
        self.flush = lambda include_footers=False: None
        self.set_etag_header = lambda: None
        self.check_etag_header = lambda: False
        self.set_status = lambda code: setattr(self, "_status_code", code)
        self._clear_headers_for_304 = lambda: None
        self.set_header = lambda name, value: self._headers.__setitem__(name, value)

def test_request_handler_finish_basic():
    """Exercise the part of RequestHandler.finish that was changed (ui cleanup)."""
    req = DummyRequest()
    handler = TestHandler(req)
    # Ensure ui is set before finish
    handler.ui = "some-ui"
    handler.finish()
    # After finish, ui should be cleared (None) regardless of the removed _break_cycles call
    assert handler.ui is None
    # request.finish should have been called
    assert req.finished is True

def test_request_handler_finish_status_204():
    """Trigger the 204/304 branch to ensure it runs without raising."""
    req = DummyRequest()
    handler = TestHandler(req)
    handler._status_code = 204
    handler._write_buffer = []
    handler.finish()
    # ui cleared as before
    assert handler.ui is None

# ---------- Helper for _HandlerDelegate ----------
class DummyDelegate:
    def __init__(self, stream_body):
        self.stream_request_body = stream_body
        self.request = types.SimpleNamespace()
        self.request.body = None
        self.request._parse_body = lambda: setattr(self.request, "parsed", True)
        self.chunks = [b"hello", b"world"]
        self.executed = False
    def execute(self):
        self.executed = True

class DummyDelegateWrapper:
    # Mimic the internal _HandlerDelegate class structure used by Tornado
    def __init__(self, delegate):
        self.delegate = delegate
    def finish(self):
        # The real _HandlerDelegate.finish is a method of the delegate itself.
        # We'll forward the call.
        return self.delegate.finish()

def test_handler_delegate_finish_stream_body():
    delegate = DummyDelegate(stream_body=True)
    wrapper = DummyDelegateWrapper(delegate)
    wrapper.finish()
    # When stream_request_body is True, request.body should stay untouched
    assert delegate.request.body is None
    # No parsing or execution should happen
    assert not hasattr(delegate.request, "parsed")
    assert delegate.executed is False

def test_handler_delegate_finish_non_stream_body():
    delegate = DummyDelegate(stream_body=False)
    wrapper = DummyDelegateWrapper(delegate)
    wrapper.finish()
    # Body should be concatenated from chunks
    assert delegate.request.body == b"helloworld"
    # Parsing should have been called
    assert getattr(delegate.request, "parsed", False) is True
    # execute should have been called
    assert delegate.executed is True

# ---------- Helper for WebSocketHandler ----------
class DummyWSConnection:
    def __init__(self):
        self.closed = False
    def on_connection_close(self):
        self.closed = True

class TestWebSocketHandler(WebSocketHandler):
    def __init__(self):
        # Bypass the normal __init__ which expects an Application and request
        self.ws_connection = DummyWSConnection()
        self._on_close_called = False
        self.closed = False
        self.on_close_called = False
    def on_close(self):
        self.on_close_called = True

def test_websocket_handler_on_connection_close():
    handler = TestWebSocketHandler()
    # Ensure ws_connection is present and on_close not yet called
    handler.on_connection_close()
    # ws_connection should be cleared
    assert handler.ws_connection is None
    # on_close should have been invoked exactly once
    assert handler.on_close_called is True
    # _on_close_called flag should be set
    assert handler._on_close_called is True

# ---------- Helper for WebSocketProtocol ----------
class TestWebSocketProtocol(WebSocketProtocol):
    def __init__(self):
        self.aborted = False
    def _abort(self):
        self.aborted = True

def test_websocket_protocol_on_connection_close():
    proto = TestWebSocketProtocol()
    proto.on_connection_close()
    assert proto.aborted is True

# ---------- Helper for WebSocketClientConnection ----------
class DummyTCPClient:
    def __init__(self):
        self.closed = False
    def close(self):
        self.closed = True

class TestWebSocketClientConnection(WebSocketClientConnection, WebSocketProtocol):
    def __init__(self, already_done=False):
        # Bypass the complex real initializer
        self.connect_future = Future()
        if already_done:
            self.connect_future.set_result(None)
        self.tcp_client = DummyTCPClient()
        self.messages = []
        self.aborted = False
    def on_message(self, message):
        self.messages.append(message)
    def _abort(self):
        self.aborted = True
    # Provide a minimal stub for the superclass method chain
    def on_connection_close(self):
        # Call the actual implementation from WebSocketClientConnection
        super(WebSocketClientConnection, self).on_connection_close()

def test_websocket_client_connection_on_connection_close_not_done():
    client = TestWebSocketClientConnection(already_done=False)
    client.on_connection_close()
    # Future should be marked as done with an exception
    assert client.connect_future.done()
    assert isinstance(client.connect_future.exception(), Exception)
    # on_message should have been called with None
    assert client.messages == [None]
    # TCP client should be closed
    assert client.tcp_client.closed is True
    # abort should have been called via super chain
    assert client.aborted is True

def test_websocket_client_connection_on_connection_close_already_done():
    client = TestWebSocketClientConnection(already_done=True)
    client.on_connection_close()
    # Future was already done; no new exception should be set
    assert client.connect_future.done()
    assert client.connect_future.exception() is None
    # on_message should still be called with None
    assert client.messages == [None]
    # TCP client closed and abort called
    assert client.tcp_client.closed is True
    assert client.aborted is True
