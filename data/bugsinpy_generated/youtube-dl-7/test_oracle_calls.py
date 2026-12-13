import re
from youtube_dl.utils import fix_kv

def _match(s):
    return re.match(r".*", s)

def test_fix_kv_boolean():
    for val in ("true", "false", "null"):
        assert fix_kv(_match(val)) == val

def test_fix_kv_double_quoted():
    s = '"hello\\\'world"'
    assert fix_kv(_match(s)) == s

def test_fix_kv_single_quoted():
    s = "'a\\\\b\\'c\"d'"
    # inner after processing: a\\b'c\"d
    expected_inner = "a\\\\b'c\\\"d"
    expected = f'"{expected_inner}"'
    assert fix_kv(_match(s)) == expected

def test_fix_kv_no_quotes():
    s = "12345"
    assert fix_kv(_match(s)) == f'"{s}"'
