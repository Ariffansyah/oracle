import sys
import builtins
from tqdm._tqdm import tqdm

# Helper classes for testing different iterable characteristics
class DummyShape:
    def __init__(self, shape):
        self.shape = shape
    # tqdm may attempt to iterate; provide a simple iterator to avoid errors
    def __iter__(self):
        return iter([])

class NoLen:
    pass


def test_len_with_none_iterable_and_total_set():
    # iterable is None, total is explicitly set
    bar = tqdm(iterable=None, total=5)
    # Trigger __len__
    _ = len(bar)


def test_len_with_iterable_having_shape_attribute():
    # iterable provides a .shape attribute, total is None
    dummy = DummyShape((3, 4))
    bar = tqdm(iterable=dummy, total=None)
    _ = len(bar)


def test_len_with_iterable_having_len():
    # iterable implements __len__, total is None
    lst = [1, 2, 3, 4]
    bar = tqdm(iterable=lst, total=None)
    _ = len(bar)


def test_len_fallback_to_self_total_when_no_shape_no_len():
    # iterable lacks shape and __len__, total is set
    no_len = NoLen()
    bar = tqdm(iterable=no_len, total=7)
    _ = len(bar)


def test_len_fallback_returns_none_when_total_not_set():
    # iterable lacks shape and __len__, total is not set (None)
    no_len = NoLen()
    bar = tqdm(iterable=no_len, total=None)
    _ = len(bar)
