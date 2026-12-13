import pytest
from youtube_dl.utils import js_to_json

def test_js_to_json_boolean_and_null():
    code = "var a = true; var b = false; var c = null;"
    result = js_to_json(code)
    _ = result

def test_js_to_json_double_quoted_string():
    code = 'var s = "Hello \\"world\\" \\\\ test";'
    result = js_to_json(code)
    _ = result

def test_js_to_json_single_quoted_string():
    code = "var s = 'Hello \\\'world\\\' \"test\" \\\\ end';"
    result = js_to_json(code)
    _ = result

def test_js_to_json_array_trailing_comma():
    code = "[1,2,3,]"
    result = js_to_json(code)
    _ = result
