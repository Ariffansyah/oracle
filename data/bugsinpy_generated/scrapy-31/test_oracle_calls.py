import pytest
from scrapy.http import Request, Response
from scrapy.http.cookies import WrappedRequest, WrappedResponse


def test_wrapped_request_get_header_existing_and_missing():
    # Create a request with a known header (bytes value)
    req = Request(url='http://example.com', headers={b'X-Name': b'Value'})
    wrapped = WrappedRequest(req)
    # Existing header should be returned as native str
    assert wrapped.get_header(b'X-Name') == 'Value'
    # Missing header should return the provided default (as native str)
    assert wrapped.get_header(b'Absent', default='default_val') == 'default_val'


def test_wrapped_request_header_items_conversion():
    # Provide multiple headers, some with multiple values
    req = Request(
        url='http://example.com',
        headers={
            b'A': [b'1', b'2'],
            b'B': b'3',
        },
    )
    wrapped = WrappedRequest(req)
    items = wrapped.header_items()
    # Convert list of tuples to a dict for easier assertions
    header_dict = {k: v for k, v in items}
    assert header_dict['A'] == ['1', '2']
    assert header_dict['B'] == ['3']


def test_wrapped_response_get_all_behavior():
    # Create a response with a header that has multiple values
    resp = Response(
        url='http://example.com',
        headers={b'Set-Cookie': [b'c1=1', b'c2=2']},
    )
    wrapped = WrappedResponse(resp)
    # get_all should return all values as native strings
    cookies = wrapped.get_all(b'Set-Cookie')
    assert cookies == ['c1=1', 'c2=2']
    # When the header is absent, an empty list should be returned
    assert wrapped.get_all(b'Non-Existent') == []
