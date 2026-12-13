import pytest
import types

# Import the module containing the changed class.
# The path is based on the repository layout; adjust if necessary.
from tornado import websocket as ws

# Helper dummy handler that records interactions.
class DummyHandler:
    def __init__(self):
        self.status = None
        self.finished = False
        self.finish_message = None
        self.written = []
        self.headers = {}
        self.request = types.SimpleNamespace()

    def set_status(self, status):
        self.status = status

    def finish(self, message=None):
        self.finished = True
        self.finish_message = message

    def write(self, data):
        self.written.append(data)

    def close(self):
        pass

# Patch the gen_log.debug used inside the module so that it does not interfere with the test output.
# The original function is restored automatically by pytest's monkeypatch fixture, but we avoid fixtures
# as required and instead replace it directly for the duration of each test.
_original_debug = ws.gen_log.debug

def _noop_debug(*args, **kwargs):
    # No‑op placeholder for gen_log.debug to keep side‑effects minimal.
    pass

# ---------------------------------------------------------------------------
# Test 1: _handle_websocket_headers raises ValueError – the new combined try/except
# should catch the exception and invoke the protocol's _abort path.
# ---------------------------------------------------------------------------
def test_accept_connection_header_error(monkeypatch):
    # Replace gen_log.debug with a no‑op.
    ws.gen_log.debug = _noop_debug

    handler = DummyHandler()
    protocol = ws.WebSocketProtocol13(handler)

    # Force _handle_websocket_headers to raise ValueError.
    def raise_value_error():
        raise ValueError("invalid headers")
    protocol._handle_websocket_headers = raise_value_error

    # Ensure _accept_connection would succeed if called.
    protocol._accept_connection = lambda: None

    # Call the method under test. It should swallow the exception and return.
    protocol.accept_connection()

    # Restore the original debug function.
    ws.gen_log.debug = _original_debug

# ---------------------------------------------------------------------------
# Test 2: _accept_connection raises ValueError – the exception should also be caught
# by the unified except block.
# ---------------------------------------------------------------------------
def test_accept_connection_accept_error(monkeypatch):
    ws.gen_log.debug = _noop_debug

    handler = DummyHandler()
    protocol = ws.WebSocketProtocol13(handler)

    # Normal header handling.
    protocol._handle_websocket_headers = lambda: None

    # Force _accept_connection to raise ValueError.
    def raise_value_error():
        raise ValueError("malformed request")
    protocol._accept_connection = raise_value_error

    protocol.accept_connection()

    ws.gen_log.debug = _original_debug

# ---------------------------------------------------------------------------
# Test 3: No exception – the connection should be accepted without triggering the
# error handling path.
# ---------------------------------------------------------------------------
def test_accept_connection_success(monkeypatch):
    ws.gen_log.debug = _noop_debug

    handler = DummyHandler()
    protocol = ws.WebSocketProtocol13(handler)

    # Both internal steps succeed.
    protocol._handle_websocket_headers = lambda: None
    protocol._accept_connection = lambda: None

    protocol.accept_connection()

    ws.gen_log.debug = _original_debug
