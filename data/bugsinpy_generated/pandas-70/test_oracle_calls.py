import numpy as np
import pandas as pd
from pandas.core.groupby.ops import BaseGrouper
from pandas.core.groupby.generic import GroupBy


def test_try_cast_returns_extension_array_type():
    # Create a Series with an ExtensionArray dtype (nullable integer)
    ser = pd.Series([1, 2, 3], dtype="Int64")
    # Obtain a GroupBy object (inherits _try_cast from _GroupBy)
    # Use a dummy grouping that puts everything in one group
    grp: GroupBy = ser.to_frame(name="col").groupby(lambda _: 0)

    # Result that would be returned from a user function – a plain list of ints
    result = [10, 20, 30]

    # Call the protected method directly
    casted = grp._try_cast(result, ser, numeric_only=False)

    # The returned object should be an ExtensionArray of the same type as the input
    # i.e., pandas.arrays.IntegerArray (dtype Int64)
    assert isinstance(casted, pd.arrays.IntegerArray)
    assert casted.dtype == ser.dtype
    # Values should match the input list, with NA handling preserved (none here)
    assert list(casted) == result


def test_cython_operation_add_integer_extension_array_no_error():
    # Prepare an integer ExtensionArray (nullable integer) as values
    values = pd.array([1, 2, 3, 4], dtype="Int64")

    # Create a minimal BaseGrouper instance without invoking its complex __init__
    bg = BaseGrouper.__new__(BaseGrouper)
    # Required attributes for _cython_operation
    bg.ngroups = 1
    # group_info is a tuple (codes, _, _); codes can be a simple array of group labels
    bg.group_info = (np.arange(len(values)), None, None)
    bg._cython_arity = {"add": 1}
    bg._filter_empty_groups = False
    bg._name_functions = {}

    # Stub methods that are called later in the workflow
    bg._get_cython_func_and_vals = lambda kind, how, vals, is_numeric: (None, vals)
    bg._aggregate = lambda result, counts, vals, codes, func, is_datetimelike, min_count: result
    bg._transform = lambda result, vals, codes, func, is_datetimelike, **kwargs: result

    # Call the method with how="add" – the removed block used to raise NotImplementedError
    result, names = bg._cython_operation(
        kind="aggregate",
        values=values,
        how="add",
        axis=0,
        min_count=-1,
    )

    # The function should complete without raising and return an ndarray (empty in this stubbed case)
    assert isinstance(result, np.ndarray)
    # Since we stubbed _aggregate to return the pre‑allocated array, its shape should match ngroups
    assert result.shape == (bg.ngroups,)
    # No names are expected for the "add" operation
    assert names is None
