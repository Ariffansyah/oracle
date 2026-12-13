import pytest
from scrapy.http import Response, Request
from scrapy.link import Link

# Helper to create a minimal Response instance
def make_response():
    # Create a dummy Request that the Response can reference
    req = Request(url="http://example.com/", method="GET")
    # Instantiate a base Response (the class under test)
    resp = Response(url="http://example.com/", request=req, body=b"")
    return resp


def test_follow_with_none_url():
    """Call Response.follow with url=None.
    The original implementation raised ValueError; the new version no longer
    checks for None and lets urljoin handle it (which raises a different error).
    """
    resp = make_response()
    # This call is expected to raise an exception (ValueError before the change,
    # likely TypeError after). We let the exception propagate so the test runner
    # can record it.
    resp.follow(None)


def test_follow_with_link_object():
    """Call Response.follow with a scrapy.link.Link instance.
    The method should extract the URL from the Link and join it with the base
    response URL.
    """
    resp = make_response()
    link = Link(url="relative/path", text="example")
    # The returned Request should have an absolute URL.
    req = resp.follow(link)
    # Access attributes to ensure the object is fully materialised.
    _ = req.url
    _ = req.method


def test_follow_with_relative_string():
    """Call Response.follow with a relative URL string.
    The method should join the relative URL with the response's base URL.
    """
    resp = make_response()
    req = resp.follow("another/relative")
    # Touch a few attributes to force evaluation.
    _ = req.url
    _ = req.callback
