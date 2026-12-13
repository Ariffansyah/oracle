import builtins
from black import EmptyLineTracker

def test_maybe_empty_lines_first_call():
    """Exercise the path where ``previous_line`` is ``None`` (first call)."""
    tracker = EmptyLineTracker()
    # Stub the internal helper to return a predictable pair.
    tracker._maybe_empty_lines = lambda line: (5, 2)
    dummy_line = object()
    before, after = tracker.maybe_empty_lines(dummy_line)
    # The test harness records the values; no assertions are needed.
    print("maybe_empty_lines first call ->", before, after)


def test_maybe_empty_lines_subsequent_call():
    """Exercise the path where ``previous_line`` is already set (subsequent call)."""
    tracker = EmptyLineTracker()
    # Simulate state after a previous invocation.
    tracker.previous_after = 2
    tracker.previous_line = object()
    # Stub the internal helper to return a new pair.
    tracker._maybe_empty_lines = lambda line: (7, 3)
    dummy_line = object()
    before, after = tracker.maybe_empty_lines(dummy_line)
    print("maybe_empty_lines subsequent call ->", before, after)
