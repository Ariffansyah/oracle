import numpy as np
import pandas._libs.tslibs as tslibs
from pandas.core.internals import concat as concat_mod


def test_get_empty_dtype_and_na_datetime_branch():
    """Execute the branch where a datetime dtype is upcasted.

    The commit changes the returned NA value for the "datetime" upcast class
    from ``np.datetime64('NaT', 'ns')`` to ``tslibs.iNaT``.  This test constructs
    ``join_units`` such that the internal logic selects the "datetime" branch.
    """
    # Force the uniform‑reindex check to be False so the code reaches the
    # upcast‑class handling logic.
    concat_mod._is_uniform_reindex = lambda x: False

    class DummyUnit:
        def __init__(self, dtype, is_na=False):
            self.dtype = dtype
            self.is_na = is_na
            # ``block`` is only inspected when ``_is_uniform_reindex`` is True;
            # a simple placeholder object is sufficient here.
            self.block = object()

    # ``du1`` provides a datetime64 dtype which triggers the "datetime" upcast.
    du1 = DummyUnit(np.dtype('datetime64[ns]'), is_na=False)
    # ``du2`` adds a second unit to avoid the early ``len(join_units) == 1``
    # shortcut and to ensure the loop processes multiple items.
    du2 = DummyUnit(np.dtype('int64'), is_na=False)

    join_units = [du1, du2]

    # Call the function; the returned ``na`` should be ``tslibs.iNaT`` after the
    # commit and ``np.datetime64('NaT', 'ns')`` before it.
    dtype, na = concat_mod._get_empty_dtype_and_na(join_units)
    # Use the results to avoid "unused variable" warnings.
    _ = dtype, na
