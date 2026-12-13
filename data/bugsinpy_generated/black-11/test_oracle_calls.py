import builtins
import types
from unittest.mock import patch
import black
from black import split_line, should_explode, token, syms, COMMA_PRIORITY

# Helper dummy objects -------------------------------------------------------
class DummyLine:
    """A minimal line object used for split_line tests."""

    def __init__(self, *, is_comment=False, should_explode=False, is_def=False, inside_brackets=False, text=""):
        self.is_comment = is_comment
        self.should_explode = should_explode
        self.is_def = is_def
        self.inside_brackets = inside_brackets
        self._text = text

    def __str__(self):
        return self._text

    # Attributes accessed only in should_explode tests – not needed here.
    leaves = []
    bracket_tracker = None

class DummyLeaf:
    def __init__(self, *, parent=None, type_=None, value=""):
        self.parent = parent
        self.type = type_
        self.value = value

class DummyParent:
    def __init__(self, type_):
        self.type = type_

class DummyBracketTracker:
    def __init__(self, priority):
        self._priority = priority

    def max_delimiter_priority(self, *, exclude=None):  # pragma: no cover – simple stub
        return self._priority

# ---------------------------------------------------------------------------

def test_split_line_comment_branch():
    """When the line is a comment, split_line should yield it unchanged and return early."""
    line = DummyLine(is_comment=True, text="# comment\n")
    result = list(split_line(line, line_length=80))
    # The function should return exactly the original line.
    assert result == [line]


def test_split_line_short_enough_branch():
    """When the line is not a comment, not exploding, and short enough, it should be yielded unchanged."""
    line = DummyLine(is_comment=False, should_explode=False, is_def=False, inside_brackets=False, text="x = 1\n")
    with patch.object(black, "is_line_short_enough", return_value=True):
        result = list(split_line(line, line_length=80))
    assert result == [line]


def test_split_line_def_branch_uses_left_hand_split():
    """When the line is a definition, split_line should call left_hand_split.
    The stubbed left_hand_split returns a new line that is a comment, causing the
    recursive call to hit the comment‑early‑return path.
    """
    # Original line – a function definition placeholder.
    original = DummyLine(is_comment=False, should_explode=False, is_def=True, inside_brackets=False, text="def foo():\n")

    # The line that left_hand_split will yield. Mark it as a comment so the
    # recursive call returns immediately.
    yielded = DummyLine(is_comment=True, text="# generated comment\n")

    def fake_left_hand_split(line, py36=False):
        # Mimic the real signature; simply yield the prepared line.
        yield yielded

    with patch.object(black, "left_hand_split", fake_left_hand_split), \
         patch.object(black, "is_line_short_enough", return_value=False):
        result = list(split_line(original, line_length=80))

    # The result should contain the line produced by left_hand_split (the comment).
    assert result == [yielded]


def test_should_explode_invalid_conditions():
    """Various early‑exit conditions of should_explode should return False."""
    line = types.SimpleNamespace(leaves=[], bracket_tracker=None)
    # 1. opening_bracket has no parent.
    opening = DummyLeaf(parent=None, type_=token.LSQB, value="[")
    assert should_explode(line, opening) is False

    # 2. parent type not in allowed set.
    opening = DummyLeaf(parent=DummyParent(type_=syms.expr), type_=token.LSQB, value="[")
    assert should_explode(line, opening) is False

    # 3. opening bracket value not a bracket.
    opening = DummyLeaf(parent=DummyParent(type_=syms.atom), type_=token.NAME, value="foo")
    assert should_explode(line, opening) is False


def test_should_explode_valid_true_and_false():
    """When all pre‑conditions are met, should_explode returns True only if the
    maximum delimiter priority equals COMMA_PRIORITY.
    """
    # Prepare a line with a single leaf that is *not* a comma.
    leaf = DummyLeaf(parent=None, type_=token.NAME, value="x")
    line = types.SimpleNamespace(
        leaves=[leaf],
        bracket_tracker=DummyBracketTracker(priority=COMMA_PRIORITY),
    )
    opening = DummyLeaf(parent=DummyParent(type_=syms.atom), type_=token.LSQB, value="[")
    # Priority matches COMMA_PRIORITY → True.
    assert should_explode(line, opening) is True

    # Change priority to something else → False.
    line.bracket_tracker = DummyBracketTracker(priority=COMMA_PRIORITY + 1)
    assert should_explode(line, opening) is False
