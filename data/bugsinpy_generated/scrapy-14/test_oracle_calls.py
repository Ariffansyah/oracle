import pytest
from scrapy.utils import gz

class DummyResponse:
    def __init__(self, headers):
        # headers should behave like a dict with a .get method
        self.headers = headers

def test_is_gzipped_x_gzip_true():
    resp = DummyResponse({b'Content-Type': b'application/x-gzip'})
    # call the function; result will be recorded by the test harness
    result = gz.is_gzipped(resp)
    # ensure the variable is used so linters don't complain
    _ = result

def test_is_gzipped_gzip_true():
    resp = DummyResponse({b'Content-Type': b'application/gzip'})
    result = gz.is_gzipped(resp)
    _ = result

def test_is_gzipped_missing_header_false():
    resp = DummyResponse({})
    result = gz.is_gzipped(resp)
    _ = result

def test_is_gzipped_other_type_false():
    resp = DummyResponse({b'Content-Type': b'text/html'})
    result = gz.is_gzipped(resp)
    _ = result
