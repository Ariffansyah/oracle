import pytest

# Import the classes from the project. Adjust the import path if necessary.
from black import EmptyLineTracker, Line


def make_line(
    *,
    depth=0,
    leaves=None,
    is_decorator=False,
    is_def=False,
    is_class=False,
    is_flow_control=False,
    is_import=False,
    is_yield=False,
    is_comment=False,
):
    """Utility to create a minimal Line instance with the required attributes.

    The real ``black.Line`` class has many more attributes, but for the purpose of
    exercising ``EmptyLineTracker._maybe_empty_lines`` we only need the ones that
    the method reads.
    """
    line = Line()
    line.depth = depth
    line.leaves = leaves if leaves is not None else []
    line.is_decorator = is_decorator
    line.is_def = is_def
    line.is_class = is_class
    line.is_flow_control = is_flow_control
    line.is_import = is_import
    line.is_yield = is_yield
    line.is_comment = is_comment
    return line


def test_maybe_empty_lines_decorator_after_comment():
    """A decorator line that follows a comment line.

    Before the commit this situation returned ``(0, 0)`` because of the removed
    ``if is_decorator and self.previous_line.is_comment`` guard. After the commit
    the guard is gone, so the function should now return ``(2, 0)`` (two newlines
    before a top‑level decorator).
    """
    tracker = EmptyLineTracker()
    # Set the previous line to be a comment.
    tracker.previous_line = make_line(is_comment=True)
    # No previous definitions recorded.
    tracker.previous_defs = []

    # Current line is a top‑level decorator with no leaves.
    current = make_line(is_decorator=True, depth=0)

    # Call the method; the test framework will record the arguments and return.
    tracker._maybe_empty_lines(current)


def test_maybe_empty_lines_decorator_between_decorators():
    """A decorator line that follows another decorator.

    This path was unchanged by the commit: the function should return ``(0, 0)``
    to avoid inserting empty lines between consecutive decorators.
    """
    tracker = EmptyLineTracker()
    # Previous line is a decorator.
    tracker.previous_line = make_line(is_decorator=True)
    tracker.previous_defs = []

    # Current line is also a decorator.
    current = make_line(is_decorator=True, depth=0)

    tracker._maybe_empty_lines(current)
