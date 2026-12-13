import asyncio
from sanic import Sanic
from sanic.server import AsyncioServer

class DummyServer:
    def __init__(self, return_value=None, raise_attr=False):
        self._return = return_value
        self._raise = raise_attr
    def start_serving(self):
        if self._raise:
            raise AttributeError("start_serving not available")
        return self._return
    def serve_forever(self):
        if self._raise:
            raise AttributeError("serve_forever not available")
        return self._return

def test_start_serving_success():
    app = Sanic("test")
    srv = AsyncioServer(app)
    dummy = DummyServer(return_value="ok")
    srv.server = dummy
    srv.start_serving()

def test_start_serving_attribute_error():
    app = Sanic("test")
    srv = AsyncioServer(app)
    dummy = DummyServer(raise_attr=True)
    srv.server = dummy
    srv.start_serving()

def test_start_serving_no_server():
    app = Sanic("test")
    srv = AsyncioServer(app)
    srv.server = None
    srv.start_serving()

def test_serve_forever_success():
    app = Sanic("test")
    srv = AsyncioServer(app)
    dummy = DummyServer(return_value="run")
    srv.server = dummy
    srv.serve_forever()

def test_serve_forever_attribute_error():
    app = Sanic("test")
    srv = AsyncioServer(app)
    dummy = DummyServer(raise_attr=True)
    srv.server = dummy
    srv.serve_forever()

def test_serve_forever_no_server():
    app = Sanic("test")
    srv = AsyncioServer(app)
    srv.server = None
    srv.serve_forever()
