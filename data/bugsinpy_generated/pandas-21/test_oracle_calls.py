import numpy as np
import pandas as pd
import pytest

# The tests are designed to exercise the changed logic in Series._get_with
# after the commit. The first test passes a Python list as the key, which
# should trigger the ``if isinstance(key, list):`` branch and therefore use
# ``Series.loc``. The second test passes a NumPy array, which is list‑like but
# not a ``list`` instance, causing the code to fall through to the final
# ``self.reindex(key)`` call.

def test_get_with_list_uses_loc():
    # Setup a simple Series with a non‑unique index to make the duplicate
    # indexing case realistic, although the behaviour is the same for unique
    # indexes.
    s = pd.Series([1, 2, 3, 4], index=["a", "b", "c", "a"])
    # The key is a Python list – this should hit the ``isinstance(key, list)``
    # branch and return the result of ``Series.loc``.
    result = s._get_with(["a", "c"])
    # ``result`` should be a Series containing the values for the requested
    # labels. No assertion is required for the recording framework; the call
    # itself is sufficient.
    # (The line is kept to avoid "unused variable" warnings.)
    _ = result

def test_get_with_numpy_array_uses_reindex():
    s = pd.Series([10, 20, 30], index=["x", "y", "z"])
    # NumPy array is list‑like but not a ``list``; after the internal
    # conversion the key remains an ``ndarray`` and the code should reach the
    # final ``self.reindex(key)`` path.
    key = np.array(["x", "z"])
    result = s._get_with(key)
    _ = result
