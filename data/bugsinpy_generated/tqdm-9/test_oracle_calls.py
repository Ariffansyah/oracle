import pytest
from tqdm._tqdm import format_sizeof, tqdm

# Tests for format_sizeof thresholds introduced in the commit
@pytest.mark.parametrize("num,expected", [
    (9.994, "9.99"),          # just below 10 -> 1.2f formatting
    (9.996, "10.00"),         # just above 10 -> rounds to 10.00
    (99.94, "99.9"),          # just below 100 -> 2.1f formatting
    (99.96, "100.0"),         # just above 100 -> rounds to 100.0
    (999.9, "1000"),          # just below 1000 -> 3.0f formatting (rounds up)
    (1000.1, "1.00K"),        # just above 1000 -> scaled to K unit
])
def test_format_sizeof_thresholds(num, expected):
    # No suffix or unit, so result should match expected string exactly
    assert format_sizeof(num) == expected

# __len__ now returns len(self.iterable) unconditionally
def test_tqdm_len_with_iterable():
    t = tqdm([1, 2, 3])
    assert len(t) == 3

def test_tqdm_len_without_iterable_raises():
    # iterable is None, total is provided – len() should raise TypeError
    t = tqdm(iterable=None, total=5)
    with pytest.raises(TypeError):
        len(t)

# __iter__ should yield the original items regardless of internal changes
def test_tqdm_iterates_normal():
    data = [10, 20, 30]
    # Use very small intervals to avoid time‑based throttling in the loop
    t = tqdm(data, mininterval=0, miniters=0)
    assert list(t) == data

def test_tqdm_iterates_when_disabled():
    data = ["a", "b", "c"]
    t = tqdm(data, disable=True)
    assert list(t) == data
