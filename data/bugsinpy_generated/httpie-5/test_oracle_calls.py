import argparse
import pytest

from httpie.cli import KeyValueType


def test_simple_separator():
    kv_type = KeyValueType(":")
    result = kv_type("foo:bar")
    assert result.key == "foo"
    assert result.value == "bar"
    assert result.sep == ":"
    assert result.orig == "foo:bar"


def test_escaped_separator_is_ignored():
    kv_type = KeyValueType(":")
    # The first ':' is escaped, the second is the real separator.
    result = kv_type("foo\\:bar:baz")
    # After unescaping the key should contain a literal ':'
    assert result.key == "foo:bar"
    assert result.value == "baz"
    assert result.sep == ":"
    assert result.orig == "foo\\:bar:baz"


def test_no_separator_raises_error():
    kv_type = KeyValueType(":")
    with pytest.raises(argparse.ArgumentTypeError):
        kv_type("foobar")


def test_multiple_separators_and_escaped_one():
    kv_type = KeyValueType("=", ":")
    # The first '=' is escaped, the second '=' is the separator we want.
    result = kv_type("a\\=b=c")
    assert result.key == "a=b"
    assert result.value == "c"
    assert result.sep == "="
    assert result.orig == "a\\=b=c"


def test_special_regex_character_separator():
    kv_type = KeyValueType("+")
    # The first '+' is escaped, the second '+' is the real separator.
    result = kv_type("a\\+b+c")
    assert result.key == "a+b"
    assert result.value == "c"
    assert result.sep == "+"
    assert result.orig == "a\\+b+c"
