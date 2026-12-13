import pytest
from youtube_dl.utils import str_to_int

def test_str_to_int_none():
    assert str_to_int(None) is None

def test_str_to_int_string_with_commas_and_plus():
    assert str_to_int('1,234+5.6') == 123456

def test_str_to_int_string_simple():
    assert str_to_int('42') == 42

def test_str_to_int_non_string_raises():
    with pytest.raises(TypeError):
        str_to_int(123)
