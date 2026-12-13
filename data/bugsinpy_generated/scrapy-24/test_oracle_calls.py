import re
import types
import pytest

from scrapy.core.downloader.handlers.http11 import TunnelingTCP4ClientEndpoint


class DummyTransport:
    def __init__(self):
        self.written = []

    def write(self, data):
        # Record what is written; keep the exact object for later inspection
        self.written.append(data)


class DummyProtocol:
    def __init__(self):
        self.transport = DummyTransport()
        # default dataReceived – will be replaced by requestTunnel
        self.dataReceived = lambda data: None


def make_endpoint(tunneled_host="example.com", tunneled_port=8080, proxy_auth=None):
    """Create a TunnelingTCP4ClientEndpoint instance without invoking its heavy __init__.
    Only the attributes used by ``requestTunnel`` are set.
    """
    endpoint = TunnelingTCP4ClientEndpoint.__new__(TunnelingTCP4ClientEndpoint)
    # attributes accessed in requestTunnel
    endpoint._tunneledHost = tunneled_host
    endpoint._tunneledPort = tunneled_port
    endpoint._proxyAuthHeader = proxy_auth
    # placeholder for internal bookkeeping
    endpoint._protocolDataReceived = None
    endpoint._protocol = None
    return endpoint


def test_response_matcher_is_regex_pattern():
    """The class attribute ``_responseMatcher`` should be a compiled regex pattern
    created from a *string* (not bytes) after the commit.
    """
    matcher = TunnelingTCP4ClientEndpoint._responseMatcher
    # It must be a compiled regular expression object
    assert isinstance(matcher, re.Pattern)
    # The pattern string should match the source in the diff
    assert matcher.pattern == "HTTP/1\\.. 200"


def test_request_tunnel_without_proxy_auth():
    """When no proxy authentication header is set, the request string must not contain
    a ``Proxy-Authorization`` line and the protocol handling is rewired correctly.
    """
    endpoint = make_endpoint(proxy_auth=None)
    protocol = DummyProtocol()
    # replace the original dataReceived with a sentinel to verify it is saved
    sentinel = lambda data: "original"
    protocol.dataReceived = sentinel

    returned = endpoint.requestTunnel(protocol)

    # The method should return the same protocol instance
    assert returned is protocol

    # Exactly one write should have happened
    assert len(protocol.transport.written) == 1
    written = protocol.transport.written[0]
    # Expected request line (no Proxy-Authorization)
    expected = f"CONNECT {endpoint._tunneledHost}:{endpoint._tunneledPort} HTTP/1.1\r\n\r\n"
    assert written == expected

    # The original dataReceived should be stored on the endpoint
    assert endpoint._protocolDataReceived is sentinel
    # The protocol's dataReceived should now point to the endpoint's handler
    assert protocol.dataReceived == endpoint.processProxyResponse
    # The endpoint should keep a reference to the protocol
    assert endpoint._protocol is protocol


def test_request_tunnel_with_proxy_auth():
    """When a proxy authentication header is provided, the request string must contain
    the ``Proxy-Authorization`` line.
    """
    auth_header = "Basic abc123"
    endpoint = make_endpoint(proxy_auth=auth_header)
    protocol = DummyProtocol()
    # set a distinct original dataReceived callable
    original = lambda data: "orig"
    protocol.dataReceived = original

    returned = endpoint.requestTunnel(protocol)

    assert returned is protocol
    assert len(protocol.transport.written) == 1
    written = protocol.transport.written[0]
    expected = (
        f"CONNECT {endpoint._tunneledHost}:{endpoint._tunneledPort} HTTP/1.1\r\n"
        f"Proxy-Authorization: {auth_header}\r\n\r\n"
    )
    assert written == expected
    # Verify bookkeeping as in the previous test
    assert endpoint._protocolDataReceived is original
    assert protocol.dataReceived == endpoint.processProxyResponse
    assert endpoint._protocol is protocol
