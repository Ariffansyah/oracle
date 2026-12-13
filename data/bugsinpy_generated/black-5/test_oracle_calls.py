import pytest

# Import internal Black classes and constants
from black import Leaf, token, syms, STANDALONE_COMMENT, normalize_prefix
from black import maybe_remove_trailing_comma, bracket_split_build_line, Line

# Helper to create a minimal Leaf with custom attributes
def make_leaf(tp, value, *, parent=None, bracket_depth=0, opening_bracket=None):
    leaf = Leaf(tp, value)
    leaf.parent = parent
    leaf.bracket_depth = bracket_depth
    leaf.opening_bracket = opening_bracket
    return leaf


def test_maybe_remove_trailing_comma_with_arglist_parent():
    """Exercise the branch where a trailing comma's parent is an arglist.

    The commit changed the condition to check only ``syms.arglist``.  This test
    creates a ``Line`` whose last leaf is a comma whose parent type is exactly
    ``syms.arglist`` and verifies that the comma is removed and the function
    returns ``True``.
    """
    # Opening '(' leaf
    opening = make_leaf(token.LPAR, "(", bracket_depth=0)
    # Trailing ',' leaf – parent is an arglist node
    dummy_parent = type("DummyParent", (), {})()
    dummy_parent.type = syms.arglist
    comma = make_leaf(token.COMMA, ",", parent=dummy_parent, bracket_depth=1)
    # Closing ')' leaf – points back to the opening leaf
    closing = make_leaf(token.RPAR, ")", bracket_depth=0, opening_bracket=opening)

    # Construct the Line object manually.  ``Line`` expects a ``depth`` argument.
    line = Line(depth=0)
    # ``Line.leaves`` is a mutable list; we populate it directly.
    line.leaves = [opening, comma]
    # ``is_import`` must be False to reach the arglist‑specific logic.
    line.is_import = False

    # Call the method under test.
    result = line.maybe_remove_trailing_comma(closing)

    # The method should have removed the trailing comma and returned True.
    assert result is True
    assert line.leaves == [opening]


def test_bracket_split_build_line_inserts_comma_for_imports():
    """Exercise the new import‑only trailing‑comma insertion logic.

    The commit removed the ``no_commas`` guard, making the insertion apply only
    when ``original.is_import`` is true.  We test two scenarios:

    1. A simple leaf list – a comma should be inserted after the last leaf.
    2. A leaf list ending with a comment – the comma should be inserted *before*
       the comment, not after it.
    """
    # Minimal dummy ``original`` line with the attributes used by the function.
    class DummyOriginal:
        def __init__(self, is_import):
            self.is_import = is_import
            self.depth = 0
        def comments_after(self, leaf):
            return []

    # Scenario 1: no comments, import line.
    original_import = DummyOriginal(is_import=True)
    leaves = [Leaf(token.NAME, "a")]
    result_line = bracket_split_build_line(leaves, original_import, opening_bracket=Leaf(token.LPAR, "("), is_body=True)
    # After the call the original ``leaves`` list should have a comma inserted.
    assert len(leaves) == 2
    assert leaves[1].type == token.COMMA
    # The resulting ``Line`` should contain the original leaf followed by the comma.
    assert result_line.leaves[0].type == token.NAME
    assert result_line.leaves[1].type == token.COMMA

    # Scenario 2: leaf list ends with a comment – comma should be placed before it.
    original_import2 = DummyOriginal(is_import=True)
    leaves2 = [Leaf(token.NAME, "b"), Leaf(STANDALONE_COMMENT, "# comment")]
    result_line2 = bracket_split_build_line(leaves2, original_import2, opening_bracket=Leaf(token.LPAR, "("), is_body=True)
    # Expect three leaves: name, comma, comment.
    assert len(leaves2) == 3
    assert leaves2[0].type == token.NAME
    assert leaves2[1].type == token.COMMA
    assert leaves2[2].type == STANDALONE_COMMENT
    # Verify ordering inside the resulting line as well.
    assert result_line2.leaves[0].type == token.NAME
    assert result_line2.leaves[1].type == token.COMMA
    assert result_line2.leaves[2].type == STANDALONE_COMMENT
