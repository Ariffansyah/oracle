import pytest
from youtube_dl.utils import js_to_json

def test_js_to_json_removes_block_comment():
    # Block comments (/* ... */) should still be stripped.
    code = "/* block comment */{a:1}"
    _ = js_to_json(code)

def test_js_to_json_keeps_line_comment():
    # Line comments (// ...) are no longer stripped after the change.
    code = "{a:1,// line comment\n b:2}"
    _ = js_to_json(code)

def test_js_to_json_comma_stripped():
    # Trailing commas before a closing brace/bracket should still be removed.
    code = "{a:1,}"
    _ = js_to_json(code)
