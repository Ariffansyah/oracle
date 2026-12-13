import pytest
from scrapy.http import Request
from scrapy.http.cookies import WrappedRequest


def test_get_origin_req_host_returns_hostname():
    """WrappedRequest.get_origin_req_host should return the hostname part of the URL."""
    url = "http://example.com/some/path?query=1"
    request = Request(url=url, headers={})
    wrapped = WrappedRequest(request)
    # The method should return "example.com"
    host = wrapped.get_origin_req_host()
    assert host == "example.com"


def test_get_origin_req_host_returns_none_for_no_hostname():
    """When the request URL has no hostname, get_origin_req_host should return None."""
    # A file URL has no network hostname
    url = "file:///tmp/somefile.txt"
    request = Request(url=url, headers={})
    wrapped = WrappedRequest(request)
    host = wrapped.get_origin_req_host()
    # urlparse_cached will yield None for hostname in this case
    assert host is None
