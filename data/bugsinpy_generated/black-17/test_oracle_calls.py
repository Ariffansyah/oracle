import io
import pytest
from black import decode_bytes, lib2to3_parse


def test_decode_bytes_nonempty():
    # Provide a simple non‑empty source so that tokenize.detect_encoding returns a line.
    src = b"print('hello')\n"
    # The function should return a tuple (contents, encoding, newline).
    contents, encoding, newline = decode_bytes(src)
    # Basic sanity checks (not strict assertions, just to exercise the code).
    assert isinstance(contents, str)
    assert isinstance(encoding, str)
    # The original source ends with LF, so newline should be "\n".
    assert newline == "\n"


def test_decode_bytes_empty():
    # An empty byte string triggers the removed early‑return path in the old version.
    # In the new version this leads to an IndexError when accessing lines[0].
    with pytest.raises(IndexError):
        decode_bytes(b"")


def test_lib2to3_parse_without_trailing_newline():
    # Source without a final newline; the function should append one and parse successfully.
    src = "a = 1"
    node = lib2to3_parse(src)
    # The result should be a lib2to3 Node instance.
    from lib2to3.pytree import Node
    assert isinstance(node, Node)


def test_lib2to3_parse_empty_string():
    # An empty string used to be handled by the slice check; the new index check raises IndexError.
    with pytest.raises(IndexError):
        lib2to3_parse("")
