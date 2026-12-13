import pytest
from black import (
    Leaf,
    Node,
    token,
    FormatError,
    FormatOn,
    FormatOff,
    UnformattedLines,
    EmptyLineTracker,
    LineGenerator,
    split_line,
    normalize_fmt_off,
    hide_fmt_off,
    DebugVisitor,
    FMT_ON,
    FMT_OFF,
    generate_comments,
    Line,
)

# Helper to create a leaf whose prefix contains a comment.
def leaf_with_prefix(prefix: str, value: str = "x", leaf_type: int = token.NAME) -> Leaf:
    return Leaf(leaf_type, value, prefix=prefix)


def test_format_error_trim_and_leaf_from_consumed():
    leaf = leaf_with_prefix("   # fmt: on", "y")
    # Consumed bytes = 3 (the three spaces before comment)
    err = FormatError(consumed=3)
    # trim_prefix should remove the first 3 characters from leaf.prefix
    err.trim_prefix(leaf)
    assert leaf.prefix == "# fmt: on"
    # leaf_from_consumed should return a new Leaf with the consumed prefix
    new_leaf = err.leaf_from_consumed(leaf)
    assert isinstance(new_leaf, Leaf)
    assert new_leaf.type == token.NEWLINE
    assert new_leaf.prefix == "   "


def test_unformatted_lines_append_and_str():
    ul = UnformattedLines(depth=0)
    # Append a leaf that triggers FormatOn via its prefix
    leaf = leaf_with_prefix("# fmt: on", "z")
    with pytest.raises(FormatOn) as exc:
        ul.append(leaf)
    # After the exception the consumed part should have been added as a leaf
    # The exception object provides the leaf via leaf_from_consumed
    added_leaf = exc.value.leaf_from_consumed(leaf)
    assert added_leaf in ul.leaves
    # When the line is not empty, __str__ should concatenate leaf strings
    ul2 = UnformattedLines(depth=0)
    leaf2 = leaf_with_prefix(" ", "a")
    ul2.append(leaf2)
    assert str(ul2) == str(leaf2)
    # Empty UnformattedLines should render a single newline
    empty_ul = UnformattedLines(depth=0)
    assert str(empty_ul) == "\n"


def test_unformatted_lines_append_comment_raises():
    ul = UnformattedLines(depth=0)
    with pytest.raises(NotImplementedError):
        ul.append_comment(Leaf(token.COMMENT, "# comment"))


def test_unformatted_lines_maybe_methods():
    ul = UnformattedLines(depth=0)
    assert ul.maybe_remove_trailing_comma(Leaf(token.COMMA, ",")) is False
    assert ul.maybe_increment_for_loop_variable(Leaf(token.NAME, "i")) is False


def test_empty_line_tracker_early_return_for_unformatted():
    tracker = EmptyLineTracker()
    ul = UnformattedLines(depth=0)
    before, after = tracker.maybe_empty_lines(ul)
    assert (before, after) == (0, 0)


def test_line_generator_line_type_switch():
    gen = LineGenerator()
    # Force current_line to be empty
    gen.current_line = Line(depth=0)
    # Call line with a different type; should replace current_line with UnformattedLines
    result = list(gen.line(indent=2, type=UnformattedLines))
    # No line emitted because current_line was empty
    assert result == []
    assert isinstance(gen.current_line, UnformattedLines)
    assert gen.current_line.depth == 2
    # Now add a leaf to make the line non‑empty and call line again
    leaf = leaf_with_prefix(" ", "b")
    gen.current_line.append(leaf)
    emitted = list(gen.line(indent=1, type=Line))
    # The previous line should be yielded
    assert len(emitted) == 1
    assert isinstance(emitted[0], UnformattedLines)
    # A new current_line of the requested type should be created
    assert isinstance(gen.current_line, Line)
    assert gen.current_line.depth == emitted[0].depth + 1


def test_line_generator_visit_default_format_off_and_on():
    gen = LineGenerator()
    # Leaf that triggers FormatOff (standalone comment in prefix)
    leaf_off = leaf_with_prefix("# fmt: off", "x")
    # The visit_default should raise FormatOff internally and then continue
    lines = list(gen.visit_default(leaf_off))
    # The first yielded line should be an UnformattedLines instance (empty line after fmt:off)
    assert any(isinstance(l, UnformattedLines) for l in lines)
    # Now test a leaf that triggers FormatOn
    leaf_on = leaf_with_prefix("# fmt: on", "y")
    # Reset generator state
    gen = LineGenerator()
    lines_on = list(gen.visit_default(leaf_on))
    # No UnformattedLines should be produced for fmt:on; the leaf should be processed normally
    assert not any(isinstance(l, UnformattedLines) for l in lines_on)


def test_generate_comments_raises_format_exceptions():
    leaf_on = leaf_with_prefix("# fmt: on", "a")
    with pytest.raises(FormatOn):
        list(generate_comments(leaf_on))
    leaf_off = leaf_with_prefix("# fmt: off", "b")
    with pytest.raises(FormatOff):
        list(generate_comments(leaf_off))


def test_split_line_handles_unformatted_lines():
    ul = UnformattedLines(depth=0)
    # split_line should yield the line unchanged when it is an UnformattedLines instance
    result = list(split_line(ul, line_length=80, py36=False, comment=False))
    assert result == [ul]


def test_normalize_fmt_off_and_hide_fmt_off_noop():
    # Create a minimal Node without any fmt:off comments
    node = Node(0, [])
    # Should run without raising and simply return
    normalize_fmt_off(node)
    # hide_fmt_off should return False when nothing to hide
    assert hide_fmt_off(node) is False


def test_debug_visitor_show_accepts_string():
    # Ensure the new signature works and does not raise
    DebugVisitor.show("a = 1")
