import builtins
import types
import pytest

# Import the project's black module (the file under test)
import black

# Helper to create a simple Leaf instance
def make_leaf(leaf_type, value="x", prefix=" "):
    # The Leaf constructor in black expects (type, value, prefix)
    return black.Leaf(leaf_type, value, prefix)


def test_is_comment_true():
    # A line with a single standalone comment leaf should be recognized as a comment
    line = black.Line()
    comment_leaf = make_leaf(black.STANDALONE_COMMENT, "# comment", "")
    line.append(comment_leaf)
    # Access the property – the test runner will record the returned value
    _ = line.is_comment


def test_is_comment_false():
    # A line with more than one leaf is not a standalone comment
    line = black.Line()
    leaf1 = make_leaf(black.NAME, "a")
    leaf2 = make_leaf(black.NAME, "b")
    line.append(leaf1)
    line.append(leaf2)
    _ = line.is_comment


def test_maybe_adapt_standalone_comment():
    # Create a line that has an open bracket (so any_open_brackets() is True)
    line = black.Line()
    # Force the bracket tracker to think a bracket is open
    line.bracket_tracker.depth = 1  # depth > 0 makes any_open_brackets() true
    # Append a leaf that is a standalone comment – this should trigger adaptation
    comment_leaf = make_leaf(black.STANDALONE_COMMENT, "# comment", "")
    line.append(comment_leaf)
    # The method returns early; we just ensure the call completes
    _ = line.is_comment


def test_maybe_remove_trailing_comma_brace():
    # Line ending with a right brace should pop the trailing comma if present
    line = black.Line()
    # Add a leaf that will be considered a trailing comma
    comma = make_leaf(black.COMMA, ",")
    line.append(comma)
    # Add a right brace leaf
    rbrace = make_leaf(black.token.RBRACE, "}")
    line.append(rbrace)
    # Call the helper directly
    result = line.maybe_remove_trailing_comma(rbrace)
    # Record the boolean result and the new length of leaves
    _ = (result, len(line.leaves))


def test_maybe_remove_trailing_comma_rsqb():
    # Line ending with a right square bracket and a comma attached to a listmaker
    line = black.Line()
    comma = make_leaf(black.COMMA, ",")
    line.append(comma)
    rsqb = make_leaf(black.token.RSQB, "]")
    # Simulate the parent being a listmaker node
    listmaker = types.SimpleNamespace(type=black.syms.listmaker)
    comma.parent = listmaker
    line.append(rsqb)
    result = line.maybe_remove_trailing_comma(rsqb)
    _ = (result, len(line.leaves))


def test_append_comment_new():
    line = black.Line()
    leaf = make_leaf(black.NAME, "a")
    line.append(leaf)
    comment = make_leaf(black.token.COMMENT, "# inline")
    # This should add the comment to the dict under the id of the last non‑delimiter leaf
    added = line.append_comment(comment)
    _ = added


def test_append_comment_existing():
    line = black.Line()
    leaf = make_leaf(black.NAME, "a")
    line.append(leaf)
    comment1 = make_leaf(black.token.COMMENT, "# first")
    line.append_comment(comment1)
    # Append a second comment that targets the same leaf (same id)
    comment2 = make_leaf(black.token.COMMENT, "# second")
    added = line.append_comment(comment2)
    _ = added


def test_last_non_delimiter_success():
    line = black.Line()
    leaf1 = make_leaf(black.COMMA, ",")
    leaf2 = make_leaf(black.NAME, "var")
    line.append(leaf1)
    line.append(leaf2)
    last = line.last_non_delimiter()
    _ = last


def test_last_non_delimiter_failure():
    line = black.Line()
    # Only delimiters (commas) – should raise LookupError
    leaf = make_leaf(black.COMMA, ",")
    line.append(leaf)
    with pytest.raises(LookupError):
        line.last_non_delimiter()


def test_str_includes_comments():
    line = black.Line()
    leaf = make_leaf(black.NAME, "x")
    line.append(leaf)
    comment = make_leaf(black.token.COMMENT, "# comment")
    line.append_comment(comment)
    # Convert to string – the test runner records the output
    _ = str(line)


def test_split_line_inside_brackets():
    # Build a line that is inside brackets and longer than the default length
    line = black.Line()
    line.inside_brackets = True
    # Add a few leaves to make the line longer than 10 characters
    for name in ["a", "b", "c", "d", "e"]:
        line.append(make_leaf(black.NAME, name))
    # Ensure the line string exceeds the limit
    result_iter = black.split_line(line, line_length=5, py36=False)
    # Exhaust the iterator so that any internal logic runs
    _ = list(result_iter)


def test_split_line_py36_passed():
    # Verify that the py36 flag is forwarded to split functions.
    # We'll use a line that triggers delimiter_split.
    line = black.Line()
    # Add a simple comma delimiter to force delimiter_split logic
    line.append(make_leaf(black.COMMA, ","))
    # Call split_line with py36=True; any exception will be recorded.
    result_iter = black.split_line(line, line_length=1, py36=True)
    _ = list(result_iter)
