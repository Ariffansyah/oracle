import pytest

from youtube_dl.utils import _match_one


def test_match_one_string_equality():
    d = {"title": "abc"}
    # simple string equality, should return True
    assert _match_one('title=abc', d) is True


def test_match_one_string_numeric_value():
    d = {"size": "123"}
    # actual value is a string, filter provides a numeric literal; the code
    # treats the comparison value as a string when the original field is a
    # string, so the comparison succeeds.
    assert _match_one('size=123', d) is True


def test_match_one_string_numeric_invalid_operator():
    d = {"size": "200"}
    # numeric operator on a string field is not allowed and should raise
    # ValueError.
    with pytest.raises(ValueError):
        _match_one('size>123', d)


def test_match_one_missing_key_none_inclusive():
    d = {}
    # The '?' after the operator makes the filter succeed when the key is
    # missing; the function returns the captured group ("?").
    result = _match_one('missing?=value', d)
    assert result == '?'


def test_match_one_missing_key_no_none_inclusive():
    d = {}
    # No '?' – the function should return None for a missing key.
    result = _match_one('missing=value', d)
    assert result is None


def test_match_one_unary_exists():
    d = {"present": 1}
    # Unary operator with empty prefix checks existence.
    assert _match_one('present', d) is True


def test_match_one_unary_not_exists():
    d = {}
    # Unary operator '!' checks non‑existence.
    assert _match_one('!absent', d) is True


def test_match_one_invalid_filter_quoted_string():
    d = {"title": "test"}
    # Quoted strings are no longer supported; the regex does not match and a
    # ValueError is raised.
    with pytest.raises(ValueError):
        _match_one('title="test"', d)
