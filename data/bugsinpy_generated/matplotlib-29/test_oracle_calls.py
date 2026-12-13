import pytest

# Import the Axis class from the project's package
from lib.matplotlib.axis import Axis


class DummyAxis(Axis):
    """A minimal concrete subclass of Axis for testing set_inverted.

    It provides the abstract methods ``get_view_interval`` and
    ``set_view_interval`` used by ``Axis.set_inverted`` and records the values
    passed to ``set_view_interval`` so the test can assert the behaviour.
    """

    def __init__(self, interval):
        # Do not call ``super().__init__`` because the real ``Axis`` expects a
        # full Matplotlib ``Axes`` object which is unnecessary for this unit
        # test.
        self._interval = interval
        self.last_set_interval = None
        self.last_ignore_flag = None

    def get_view_interval(self):
        return self._interval

    def set_view_interval(self, a, b, *, ignore=False):
        # Record the arguments for later inspection.
        self.last_set_interval = (a, b)
        self.last_ignore_flag = ignore

    # The base class may reference ``axes`` attribute in other methods; we
    # provide a dummy placeholder to avoid attribute errors if they are accessed
    # inadvertently.
    axes = None


def test_set_inverted_true_swaps_interval():
    """When ``inverted`` is True the interval should be reversed.

    Starting interval is (1, 5). After calling ``set_inverted(True)`` the
    ``set_view_interval`` method must receive (5, 1) and ``ignore`` must be
    True.
    """
    dummy = DummyAxis((1, 5))
    dummy.set_inverted(True)
    assert dummy.last_set_interval == (5, 1)
    assert dummy.last_ignore_flag is True


def test_set_inverted_false_orders_interval():
    """When ``inverted`` is False the interval should be ordered ascending.

    Starting interval is (5, 1) – a reversed interval. After calling
    ``set_inverted(False)`` the ``set_view_interval`` method must receive the
    ordered pair (1, 5) and ``ignore`` must be True.
    """
    dummy = DummyAxis((5, 1))
    dummy.set_inverted(False)
    assert dummy.last_set_interval == (1, 5)
    assert dummy.last_ignore_flag is True


def test_set_inverted_no_change_when_equal():
    """If the view interval is already equal, the method should still call
    ``set_view_interval`` with the same values.
    """
    dummy = DummyAxis((3, 3))
    dummy.set_inverted(True)
    assert dummy.last_set_interval == (3, 3)
    assert dummy.last_ignore_flag is True
    dummy = DummyAxis((3, 3))
    dummy.set_inverted(False)
    assert dummy.last_set_interval == (3, 3)
    assert dummy.last_ignore_flag is True
