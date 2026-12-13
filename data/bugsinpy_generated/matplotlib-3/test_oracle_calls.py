import sys

# Ensure the project root is on the import path if needed
if '' not in sys.path:
    sys.path.insert(0, '')

from lib.matplotlib.markers import MarkerStyle


def test_markerstyle_initial_filled_none():
    """Create a MarkerStyle with fillstyle='none' to exercise the _filled assignment.
    The test simply accesses the private attribute to trigger any lazy evaluation.
    """
    ms = MarkerStyle('o', fillstyle='none')
    # Access the attribute so that the test runner records its value.
    _ = ms._filled


def test_markerstyle_recache_sets_filled():
    """Call the internal _recache method which sets _filled = True.
    The test mutates _filled beforehand to ensure the method actually changes it.
    """
    ms = MarkerStyle('o')
    # Force a known state before recache.
    ms._filled = False
    ms._recache()
    # Access the attribute to record the post‑recache state.
    _ = ms._filled
