import pytest
import pandas as pd


def test_append_empty_list():
    """Calling ``DataFrame.append`` with an empty list triggers the new
    combined ``isinstance`` check, which attempts to access ``other[0]`` and
    raises ``IndexError`` after the commit. Before the commit this path was
    guarded by an explicit ``if not other: pass`` block and no exception was
    raised. The test simply invokes the method; any exception is recorded by
    the test harness.
    """
    df = pd.DataFrame({"A": [1]})
    # The call is expected to raise IndexError after the change.
    df.append([])


def test_append_list_of_dicts():
    """Append a non‑empty list of dict‑like objects. This exercises the branch
    that creates a ``DataFrame`` from the list and, if column names align, re‑
    indexes the new frame. The behavior is unchanged by the commit, but the
    call must be exercised to record the arguments and return value.
    """
    df = pd.DataFrame({"A": [1]}, columns=["A"])
    other = [{"A": 2, "B": 3}]
    result = df.append(other)
    # Access an attribute to ensure the result is materialised.
    _ = result.columns


def test_append_list_containing_dataframe():
    """Append a list whose first element is already a ``DataFrame``. The
    conditional ``and not isinstance(other[0], DataFrame)`` should evaluate to
    ``False`` so the list is left untouched and concatenated directly.
    """
    df = pd.DataFrame({"A": [1]})
    other_df = pd.DataFrame({"A": [2]})
    result = df.append([other_df])
    _ = result
