import builtins
import types
import numpy as np
import pytest

from tqdm.contrib import tenumerate

# Helper dummy tqdm class to capture arguments and behave like an iterable
class DummyTqdm:
    """Simple stand‑in for tqdm that records how it was instantiated.

    It stores the *iterable* passed, any positional *args* after the iterable,
    and the keyword arguments in the module‑level list ``captured``.  The
    instance itself is iterable, yielding the original *iterable* unchanged.
    """
    captured = []  # type: list

    def __init__(self, iterable, *args, **kwargs):
        # Record the call details for later inspection
        DummyTqdm.captured.append((iterable, args, kwargs))
        self._iterable = iterable

    def __iter__(self):
        return iter(self._iterable)

    # When tenumerate returns the dummy directly (numpy branch) we want a
    # recognizable sentinel value.
    def __repr__(self):
        return f"<DummyTqdm id={id(self)}>"


def setup_function(function):
    """Reset the captured calls before each test.

    Pytest calls this automatically for each test function defined in the
    module when it is present.
    """
    DummyTqdm.captured.clear()


def test_tenumerate_default_branch():
    """Exercise the non‑numpy path and verify that *start* is passed to the
    tqdm class as a positional argument, not to ``enumerate``.
    """
    data = ["a", "b", "c"]
    start_index = 5

    result = tenumerate(data, start=start_index, tqdm_class=DummyTqdm)

    # ``result`` is an enumerate object; convert to a list for easy checking.
    enumerated = list(result)
    assert enumerated == [(0, "a"), (1, "b"), (2, "c")]

    # Exactly one call to DummyTqdm should have been recorded.
    assert len(DummyTqdm.captured) == 1
    iterable_passed, args_passed, kwargs_passed = DummyTqdm.captured[0]

    # The iterable given to DummyTqdm must be the original data.
    assert iterable_passed is data
    # The first positional argument after the iterable must be the ``start``
    # value supplied to tenumerate.
    assert args_passed == (start_index,)
    # No unexpected keyword arguments should be present.
    assert kwargs_passed == {}


def test_tenumerate_numpy_branch():
    """Exercise the numpy branch where the function forwards ``np.ndenumerate``
    to the tqdm class and returns the class instance directly.
    """
    arr = np.array([[1, 2], [3, 4]])
    total_expected = arr.size

    result = tenumerate(arr, tqdm_class=DummyTqdm)

    # The function should return the DummyTqdm instance itself.
    assert isinstance(result, DummyTqdm)

    # Verify that DummyTqdm was called exactly once.
    assert len(DummyTqdm.captured) == 1
    iterable_passed, args_passed, kwargs_passed = DummyTqdm.captured[0]

    # The iterable passed to DummyTqdm must be the generator returned by
    # ``np.ndenumerate``.
    # ``np.ndenumerate`` yields (index_tuple, value) pairs; we can compare a few.
    first_five = list(iterable_passed)[:3]
    assert first_five == [((0, 0), 1), ((0, 1), 2), ((1, 0), 3)]

    # No positional arguments should be supplied after the iterable for the
    # numpy branch.
    assert args_passed == ()
    # The ``total`` keyword argument must be present and equal to the array size.
    assert kwargs_passed.get("total") == total_expected
