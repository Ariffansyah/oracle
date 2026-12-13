import pandas as pd
import pytest


def test_series_getitem_scalar_integer_non_integer_index():
    """Trigger the __getitem__ path that used to call ``iloc`` and now calls ``_get_values``.

    The Series has a non‑integer index so the integer key falls through to the
    ``else`` branch where ``_get_values`` is used.
    """
    # Series with an object index (strings) – not an integer or floating index.
    s = pd.Series([10, 20, 30, 40], index=["a", "b", "c", "d"])
    # Access by integer position; this should exercise the changed line.
    _ = s[2]


def test_series__get_with_integer_non_integer_index():
    """Directly call the internal ``_get_with`` method to hit the same logic.

    Using an integer key on a Series whose index is not integer‑like forces the
    ``_get_values`` path inside ``_get_with``.
    """
    s = pd.Series([10, 20, 30, 40], index=["a", "b", "c", "d"])
    # Call the private helper that contains the logic changed by the commit.
    _ = s._get_with(2)
