import pytest
from lib.matplotlib import axis as axis_mod

class DummyLim:
    pass

class DummyAxes:
    def __init__(self):
        self.xlim = DummyLim()

class DummyAxis:
    def __init__(self):
        self.axes = DummyAxes()
        self.stale = False

def _get_setter():
    # The generated getter is not needed for the tests, only the setter.
    _, setter = axis_mod._make_getset_interval('dummy_method', 'xlim', 'interval')
    return setter

def test_setter_else_branch():
    """Exercise the branch where ``oldmin >= oldmax``.

    The commit changed the order of arguments passed to the recursive call.
    With an initial interval of (5, 3) the new logic should result in an
    interval of (3, 1) after calling ``setter`` with ``vmin=1`` and ``vmax=2``.
    """
    dummy = DummyAxis()
    # Set up the initial interval so that oldmin (5) >= oldmax (3).
    dummy.axes.xlim.interval = (5, 3)
    setter = _get_setter()
    # Call the setter; ``ignore`` defaults to False.
    setter(dummy, 1, 2)
    # The recursive call with ``ignore=True`` should have stored the new tuple.
    assert dummy.axes.xlim.interval == (3, 1)
    # The setter marks the axis as stale.
    assert dummy.stale is True

def test_setter_if_branch():
    """Exercise the branch where ``oldmin < oldmax``.

    This branch was unchanged by the commit, but we include it to ensure the
    generated setter still works for the normal case.
    """
    dummy = DummyAxis()
    # Set up the initial interval so that oldmin (2) < oldmax (5).
    dummy.axes.xlim.interval = (2, 5)
    setter = _get_setter()
    setter(dummy, 1, 3)
    # Expected interval: (min(1, 3, 2) = 1, max(1, 3, 5) = 5)
    assert dummy.axes.xlim.interval == (1, 5)
    assert dummy.stale is True
