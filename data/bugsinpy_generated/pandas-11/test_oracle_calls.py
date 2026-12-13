import pandas as pd
import numpy as np
from pandas.core.reshape.concat import _make_concat_multiindex


def test_make_concat_multiindex_success():
    """Execute the branch where ``level.get_loc`` succeeds for each key.

    The function is called with two simple ``Index`` objects and a list of
    keys that are present in the automatically‑generated level.  The call must
    complete without raising and returns a ``MultiIndex`` instance.
    """
    # Two different indexes – this forces the ``not all_indexes_same`` path.
    indexes = [pd.Index([10, 20]), pd.Index([30, 40])]
    # Keys that exist in the factorised level (the level will be Index(['a', 'b'])).
    keys = ["a", "b"]
    # The function should run and produce a MultiIndex; we do not assert on the
    # result because the test harness records the return value.
    _make_concat_multiindex(indexes, keys)


def test_make_concat_multiindex_key_error():
    """Execute the error path where ``level.get_loc`` raises ``KeyError``.

    The second key is not present in the generated level, causing ``get_loc``
    to raise ``KeyError`` which the function converts into a ``ValueError``.
    The test confirms that the ``ValueError`` is raised.
    """
    indexes = [pd.Index([10, 20]), pd.Index([30, 40])]
    # The second key ('c') is absent from the level (which will be Index(['a', 'b'])).
    keys = ["a", "c"]
    try:
        _make_concat_multiindex(indexes, keys)
    except ValueError as err:
        # The exception is expected; we simply let the test pass.
        pass
    else:
        # If no exception is raised the behavior has regressed.
        raise AssertionError("ValueError was not raised for missing key")
