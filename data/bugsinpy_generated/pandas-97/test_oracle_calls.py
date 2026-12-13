import pandas as pd


def test_union_fast_path():
    idx1 = pd.TimedeltaIndex(["1 days", "2 days"])
    idx2 = pd.TimedeltaIndex(["3 days", "4 days"])
    # Triggers the fast union path (no sort argument needed after commit)
    result = idx1.union(idx2)
    # result is recorded by the test harness


def test_union_slow_path():
    idx1 = pd.TimedeltaIndex(["1 days", "3 days"])
    idx2 = pd.TimedeltaIndex(["2 days", "4 days"])
    # Overlapping ranges force the fallback path
    result = idx1.union(idx2)


def test_fast_union_sorted_non_overlap():
    idx1 = pd.TimedeltaIndex(["1 days", "2 days"])
    idx2 = pd.TimedeltaIndex(["3 days", "4 days"])
    # self[0] <= other[0] and left_end < right_end
    result = idx1._fast_union(idx2)


def test_fast_union_unsorted():
    idx1 = pd.TimedeltaIndex(["3 days", "4 days"])
    idx2 = pd.TimedeltaIndex(["1 days", "2 days"])
    # self[0] > other[0] triggers the swap branch
    result = idx1._fast_union(idx2)


def test_fast_union_overlap_return_left():
    idx1 = pd.TimedeltaIndex(["1 days", "5 days"])
    idx2 = pd.TimedeltaIndex(["2 days", "3 days"])
    # left_end >= right_end, should return left without concatenation
    result = idx1._fast_union(idx2)


def test_fast_union_empty_other():
    idx1 = pd.TimedeltaIndex(["1 days"])
    empty = pd.TimedeltaIndex([])
    # Empty other should return a view of self
    result = idx1._fast_union(empty)


def test_fast_union_empty_self():
    empty = pd.TimedeltaIndex([])
    idx2 = pd.TimedeltaIndex(["1 days"])
    # Empty self should return a view of other
    result = empty._fast_union(idx2)
