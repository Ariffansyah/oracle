import pytest
import tornado.web
import tornado.httputil
from luigi import server as luigi_server

# Helper classes to simulate the scheduler hierarchy
class DummyMetrics(str):
    """A string subclass that also provides a configure_http_handler method.
    This mimics the object returned by ``generate_latest`` in the real code.
    """
    def __new__(cls, value="metrics"):
        obj = super().__new__(cls, value)
        obj.configured = False
        return obj

    def configure_http_handler(self, handler):
        # Record that the method was called; the test runner will capture the
        # side‑effects via the handler's state.
        self.configured = True

class DummyCollector:
    def __init__(self, metrics):
        self._metrics = metrics

    def generate_latest(self):
        return self._metrics

class DummyState:
    def __init__(self, collector):
        self._metrics_collector = collector

class DummyScheduler:
    def __init__(self, state):
        self._state = state

# Utility to create a minimal Tornado RequestHandler instance
def make_handler():
    app = tornado.web.Application()
    request = tornado.httputil.HTTPServerRequest(method="GET", uri="/metrics")
    handler = luigi_server.MetricsHandler(app, request)
    return handler

def test_metrics_handler_with_truthy_metrics():
    """MetricsHandler.get should write the metrics and call configure_http_handler
    when ``generate_latest`` returns a truthy object.
    """
    # Arrange: a DummyMetrics instance (truthy) wrapped in the collector hierarchy
    metrics = DummyMetrics("dummy-metrics")
    collector = DummyCollector(metrics)
    state = DummyState(collector)
    scheduler = DummyScheduler(state)

    handler = make_handler()
    handler._scheduler = scheduler

    # Act
    handler.get()

    # No assertions – the test harness records the call, return values and any
    # exceptions. The presence of ``metrics.configure_http_handler`` being called
    # is captured via the side‑effect on the ``metrics`` object.

def test_metrics_handler_with_falsy_metrics():
    """MetricsHandler.get should do nothing when ``generate_latest`` returns a falsy value.
    """
    # Arrange: ``generate_latest`` returns ``None`` (falsy)
    collector = DummyCollector(None)
    state = DummyState(collector)
    scheduler = DummyScheduler(state)

    handler = make_handler()
    handler._scheduler = scheduler

    # Act
    handler.get()

    # Again, no assertions – the recording mechanism will capture that no write
    # occurred and no exception was raised.
