import pytest
from scrapy.downloadermiddlewares.robotstxt import RobotsTxtMiddleware
from twisted.internet.defer import Deferred


def test_robots_error_calls_callback_and_removes_parser():
    """Ensure that _robots_error pops the parser and invokes its callback with None.

    The middleware stores Deferred objects in ``self._parsers`` keyed by netloc.
    The commit changed the implementation to use ``pop`` and then call the
    callback. This test sets up a dummy Deferred, records the callback argument,
    invokes the method and checks both the callback result and that the entry
    has been removed from the internal dictionary.
    """
    # Create a middleware instance without invoking its original __init__ (which
    # expects a Scrapy crawler). We only need the ``_parsers`` attribute for the
    # test.
    middleware = RobotsTxtMiddleware.__new__(RobotsTxtMiddleware)
    middleware._parsers = {}

    netloc = "example.com"
    # Prepare a Deferred that records the value passed to its callback.
    d = Deferred()
    callback_results = []
    d.addCallback(lambda result: callback_results.append(result))
    middleware._parsers[netloc] = d

    # Simulate a failure object – the concrete type is irrelevant for the
    # current implementation.
    failure = Exception("simulated failure")

    # Call the method under test.
    middleware._robots_error(failure, netloc)

    # The Deferred's callback should have been invoked with ``None``.
    assert callback_results == [None]
    # The parser entry must have been removed from the internal dict.
    assert netloc not in middleware._parsers
