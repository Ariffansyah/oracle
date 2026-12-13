import pytest
from tqdm._tqdm import tqdm


def test_bool_total_positive():
    """bool(tqdm) when total > 0 and no iterable."""
    obj = tqdm(total=5, iterable=None, disable=True)
    result = bool(obj)
    # result is recorded by the test harness


def test_bool_total_zero():
    """bool(tqdm) when total == 0 and no iterable."""
    obj = tqdm(total=0, iterable=None, disable=True)
    result = bool(obj)


def test_bool_no_total_no_iterable():
    """bool(tqdm) when both total and iterable are None – should raise TypeError before the change."""
    obj = tqdm(total=None, iterable=None, disable=True)
    try:
        result = bool(obj)
    except Exception as e:
        result = e


def test_bool_iterable_nonempty():
    """bool(tqdm) when an iterable is provided and total is None – non‑empty iterable."""
    obj = tqdm(iterable=[1, 2, 3], total=None, disable=True)
    result = bool(obj)


def test_bool_iterable_empty():
    """bool(tqdm) when an iterable is provided and total is None – empty iterable."""
    obj = tqdm(iterable=[], total=None, disable=True)
    result = bool(obj)


def test_nonzero_method():
    """Calling __nonzero__ directly – existed before the change, removed after."""
    obj = tqdm(total=1, iterable=None, disable=True)
    try:
        result = obj.__nonzero__()
    except Exception as e:
        result = e
