import pytest
from youtube_dl.utils import js_to_json

def test_js_to_json_simple_identifier():
    code = "myVar"
    js_to_json(code)

def test_js_to_json_identifier_starting_with_e():
    code = "eVar"
    js_to_json(code)

def test_js_to_json_identifier_with_underscore():
    code = "_private"
    js_to_json(code)

def test_js_to_json_true_false_null():
    code = "true false null"
    js_to_json(code)

def test_js_to_json_hex_integer():
    code = "0x1A"
    js_to_json(code)

def test_js_to_json_octal_integer():
    code = "0123"
    js_to_json(code)

def test_js_to_json_string_literal():
    code = "'string\\nwith\\'quotes'"
    js_to_json(code)

def test_js_to_json_comment_and_comma():
    code = "{a:1, // comment\n b:2,}"
    js_to_json(code)

def test_js_to_json_complex():
    code = "obj.prop1 + obj2['key']"
    js_to_json(code)
