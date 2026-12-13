import pytest

# Import the functions to be tested from the project module
import black
from blib2to3 import pytree, token, syms


def find_leaf(node, token_type):
    """Return the first leaf of the given token type in the tree.

    Raises ValueError if not found – the test will then fail, which is fine.
    """
    for leaf in node.leaves():
        if leaf.type == token_type:
            return leaf
    raise ValueError(f"Leaf of type {token_type} not found")


def test_lib2to3_parse_success():
    # Simple, syntactically correct source – should parse without error.
    src = "a = 1\n"
    node = black.lib2to3_parse(src)
    # The result should be a Node (not a Leaf) and contain at least one child.
    assert isinstance(node, black.Node)
    assert len(list(node.children)) > 0


def test_lib2to3_parse_error():
    # Source with a syntax error – lib2to3 should raise ParseError which we
    # convert to a ValueError with a helpful message.
    src = "def broken(\n"  # missing closing parenthesis and colon
    with pytest.raises(ValueError) as excinfo:
        black.lib2to3_parse(src)
    msg = str(excinfo.value)
    # The message must contain the marker we added in the new code.
    assert "Cannot parse:" in msg
    # It should also contain a line number (1) and a column number.
    assert "1:" in msg


def test_whitespace_comment():
    # A comment leaf should always return double space.
    src = "# comment\n"
    node = black.lib2to3_parse(src)
    leaf = find_leaf(node, token.COMMENT)
    assert black.whitespace(leaf) == "  "


def test_whitespace_colon_in_function_def():
    # The colon after a function definition is not inside a subscript –
    # whitespace should return NO (empty string).
    src = "def f():\n    pass\n"
    node = black.lib2to3_parse(src)
    colon_leaf = find_leaf(node, token.COLON)
    assert black.whitespace(colon_leaf) == ""


def test_whitespace_keyword_argument():
    # In a call like foo(bar=1), the leaf representing the number follows an
    # EQUAL token inside an arglist – the function should return NO.
    src = "foo(bar=1)\n"
    node = black.lib2to3_parse(src)
    number_leaf = find_leaf(node, token.NUMBER)
    assert black.whitespace(number_leaf) == ""


def test_whitespace_subscript_colon():
    # The colon inside a slice (a[1:2]) should produce NO.
    src = "a[1:2]\n"
    node = black.lib2to3_parse(src)
    colon_leaf = find_leaf(node, token.COLON)
    assert black.whitespace(colon_leaf) == ""


def test_whitespace_math_operator():
    # After a binary operator like '+' the whitespace should be omitted.
    src = "x + y\n"
    node = black.lib2to3_parse(src)
    # The leaf after '+' is the name 'y'.
    name_leaf = find_leaf(node, token.NAME)
    # Ensure the preceding leaf is a PLUS operator.
    assert name_leaf.prev_sibling.type == token.PLUS
    assert black.whitespace(name_leaf) == ""


def test_assert_equivalent_src_parse_error():
    # Provide an invalid source string; the new implementation should raise
    # AssertionError with a concise message.
    bad_src = "def broken(\n"  # syntax error
    good_dst = "a = 1\n"
    with pytest.raises(AssertionError) as excinfo:
        black.assert_equivalent(bad_src, good_dst)
    assert str(excinfo.value).startswith("cannot parse source:")
