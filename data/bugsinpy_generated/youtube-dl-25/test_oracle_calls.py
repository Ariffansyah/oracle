import re
import pytest
from youtube_dl import utils

def _make_match(s: str):
    """Return a regex match object whose group(0) is the entire string ``s``.
    This mimics the match object passed to ``fix_kv`` when used as a replacement
    function in ``re.sub``.
    """
    return re.match(r'.*', s)

def test_fix_kv_hexadecimal():
    m = _make_match('0x1A')
    # 0x1A == 26 in decimal
    assert utils.fix_kv(m) == '26'

def test_fix_kv_hexadecimal_with_colon():
    m = _make_match('0x1A:')
    # Ends with ':' should produce a quoted key
    assert utils.fix_kv(m) == '"26":'

def test_fix_kv_octal():
    m = _make_match('0123')
    # 0123 (octal) == 83 in decimal
    assert utils.fix_kv(m) == '83'

def test_fix_kv_octal_with_colon():
    m = _make_match('0123:')
    assert utils.fix_kv(m) == '"83":'

def test_fix_kv_string_escape():
    # The string contains an escaped hex sequence \x41 which should be transformed
    # to the Unicode escape \u0041 by the replacement logic.
    m = _make_match("'\\x41'")
    assert utils.fix_kv(m) == '"\\u0041"'

def test_fix_kv_non_integer():
    m = _make_match('foo')
    assert utils.fix_kv(m) == '"foo"'

def test_fix_kv_literals():
    for literal in ('true', 'false', 'null'):
        m = _make_match(literal)
        assert utils.fix_kv(m) == literal

def test_fix_kv_comment_and_comma():
    # Comment should be stripped to an empty string
    m_comment = _make_match('/* comment */')
    assert utils.fix_kv(m_comment) == ''
    # A solitary comma should also be stripped
    m_comma = _make_match(',')
    assert utils.fix_kv(m_comma) == ''
