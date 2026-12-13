import token
from lib2to3.pytree import Leaf

# The module under test lives at the repository root as ``black.py``.
# Import the class directly from that module.
from black import BracketTracker


def test_maybe_increment_for_loop_variable_true():
    """When the leaf is the ``for`` keyword the method should increment depth
    and the internal counter and return ``True``.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.NAME, "for")
    result = tracker.maybe_increment_for_loop_variable(leaf)
    assert result is True
    assert tracker.depth == 1
    assert tracker._for_loop_variable == 1


def test_maybe_increment_for_loop_variable_false():
    """A leaf that is not ``for`` must leave the tracker unchanged and return
    ``False``.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.NAME, "while")
    result = tracker.maybe_increment_for_loop_variable(leaf)
    assert result is False
    assert tracker.depth == 0
    assert tracker._for_loop_variable == 0


def test_maybe_decrement_after_for_loop_variable_true():
    """When the tracker has a pending ``for`` variable and the leaf is the
    ``in`` keyword the method should decrement depth and the counter and return
    ``True``.
    """
    tracker = BracketTracker()
    # Simulate that we have already seen a ``for``.
    tracker.depth = 1
    tracker._for_loop_variable = 1
    leaf = Leaf(token.NAME, "in")
    result = tracker.maybe_decrement_after_for_loop_variable(leaf)
    assert result is True
    assert tracker.depth == 0
    assert tracker._for_loop_variable == 0


def test_maybe_decrement_after_for_loop_variable_false():
    """If there is no pending ``for`` variable or the leaf is not ``in`` the
    method must return ``False`` and leave the state untouched.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.NAME, "in")
    result = tracker.maybe_decrement_after_for_loop_variable(leaf)
    assert result is False
    assert tracker.depth == 0
    assert tracker._for_loop_variable == 0


def test_maybe_increment_lambda_arguments_true():
    """When the leaf is the ``lambda`` keyword the method should increment depth
    and the internal lambda‑argument counter and return ``True``.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.NAME, "lambda")
    result = tracker.maybe_increment_lambda_arguments(leaf)
    assert result is True
    assert tracker.depth == 1
    assert tracker._lambda_arguments == 1


def test_maybe_increment_lambda_arguments_false():
    """A leaf that is not ``lambda`` must leave the tracker unchanged and return
    ``False``.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.NAME, "def")
    result = tracker.maybe_increment_lambda_arguments(leaf)
    assert result is False
    assert tracker.depth == 0
    assert tracker._lambda_arguments == 0


def test_maybe_decrement_after_lambda_arguments_true():
    """When a lambda argument block is open and the leaf is a colon the method
    should decrement depth and the counter and return ``True``.
    """
    tracker = BracketTracker()
    tracker.depth = 1
    tracker._lambda_arguments = 1
    leaf = Leaf(token.COLON, ":")
    result = tracker.maybe_decrement_after_lambda_arguments(leaf)
    assert result is True
    assert tracker.depth == 0
    assert tracker._lambda_arguments == 0


def test_maybe_decrement_after_lambda_arguments_false():
    """If there is no pending lambda argument counter or the leaf is not a colon
    the method must return ``False`` and keep the state unchanged.
    """
    tracker = BracketTracker()
    leaf = Leaf(token.COLON, ":")
    result = tracker.maybe_decrement_after_lambda_arguments(leaf)
    assert result is False
    assert tracker.depth == 0
    assert tracker._lambda_arguments == 0
