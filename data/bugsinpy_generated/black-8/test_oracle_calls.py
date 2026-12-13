import pytest

# The tests exercise the changed logic in black.bracket_split_build_line.
# They focus on the handling of trailing commas for import statements when
# building a line for a body inside brackets.

from black import bracket_split_build_line, Leaf, Line, token


def _get_children(line):
    """Return the list of leaf nodes stored in a Line.

    The internal attribute name differs between Black versions (``children``
    or ``_leafs``).  This helper abstracts that detail.
    """
    if hasattr(line, "children"):
        return line.children
    if hasattr(line, "_leafs"):
        return line._leafs
    raise AttributeError("Line object has no attribute for child leaves")


def test_import_adds_comma_when_missing():
    # Original line is an import, leaves do NOT end with a comma.
    leaves = [Leaf(token.NAME, "a")]
    original = Line(depth=0)
    original.is_import = True
    opening_bracket = Leaf(token.LPAR, "(")

    result = bracket_split_build_line(leaves, original, opening_bracket, is_body=True)

    commas = [leaf for leaf in _get_children(result) if leaf.type == token.COMMA]
    assert len(commas) == 1, "A missing trailing comma should be added for imports"
    # The comma should be the last leaf in the result.
    assert _get_children(result)[-1].type == token.COMMA


def test_import_keeps_existing_comma():
    # Original line is an import, leaves already end with a comma.
    leaves = [Leaf(token.NAME, "a"), Leaf(token.COMMA, ",")]
    original = Line(depth=0)
    original.is_import = True
    opening_bracket = Leaf(token.LPAR, "(")

    result = bracket_split_build_line(leaves, original, opening_bracket, is_body=True)

    commas = [leaf for leaf in _get_children(result) if leaf.type == token.COMMA]
    # Only the original comma should be present – no duplicate added.
    assert len(commas) == 1
    # Ensure the comma is still the last leaf.
    assert _get_children(result)[-1].type == token.COMMA


def test_non_import_does_not_add_comma():
    # Original line is NOT an import; even if leaves lack a comma, none should be added.
    leaves = [Leaf(token.NAME, "a")]
    original = Line(depth=0)
    original.is_import = False
    opening_bracket = Leaf(token.LPAR, "(")

    result = bracket_split_build_line(leaves, original, opening_bracket, is_body=True)

    commas = [leaf for leaf in _get_children(result) if leaf.type == token.COMMA]
    assert len(commas) == 0, "Non‑import lines should not receive a trailing comma"


def test_is_body_false_does_not_modify_leaves():
    # When is_body is False, the function should leave leaves untouched regardless of import status.
    leaves = [Leaf(token.NAME, "a")]
    original = Line(depth=0)
    original.is_import = True
    opening_bracket = Leaf(token.LPAR, "(")

    result = bracket_split_build_line(leaves, original, opening_bracket, is_body=False)

    commas = [leaf for leaf in _get_children(result) if leaf.type == token.COMMA]
    assert len(commas) == 0, "is_body=False should prevent any comma insertion"
    # The result should contain exactly the original leaf.
    assert len(_get_children(result)) == 1
    assert _get_children(result)[0].type == token.NAME
