import pytest

def test_url_concat_none_args():
    from tornado.httputil import url_concat
    with pytest.raises(TypeError):
        url_concat("http://example.com/foo", None)

def test_url_concat_dict():
    from tornado.httputil import url_concat
    result = url_concat("http://example.com/foo", {"c": "d"})
    # result should be 'http://example.com/foo?c=d'


def test_url_concat_list():
    from tornado.httputil import url_concat
    result = url_concat("http://example.com/foo?a=b", [("c", "d"), ("c", "d2")])
    # result should be 'http://example.com/foo?a=b&c=d&c=d2'


def test_url_concat_tuple():
    from tornado.httputil import url_concat
    result = url_concat("http://example.com/foo", (("c", "d"),))
    # result should be 'http://example.com/foo?c=d'


def test_url_concat_invalid_type():
    from tornado.httputil import url_concat
    with pytest.raises(TypeError):
        url_concat("http://example.com/foo", 123)
