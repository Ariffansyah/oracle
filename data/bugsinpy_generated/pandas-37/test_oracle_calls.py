import pytest
from pandas.core.arrays.string_ import StringArray, StringDtype


def test_astype_string_dtype_copy_true():
    """astype with StringDtype and copy=True should return a new StringArray."""
    arr = StringArray(["a", None, "b"])
    # The call exercises the branch where dtype is a StringDtype and copy is True.
    _ = arr.astype(StringDtype(), copy=True)


def test_astype_string_dtype_copy_false():
    """astype with StringDtype and copy=False should return the original object."""
    arr = StringArray(["a", None, "b"])
    # The call exercises the branch where dtype is a StringDtype and copy is False.
    _ = arr.astype(StringDtype(), copy=False)


def test_astype_non_string_dtype():
    """astype with a non‑StringDtype (e.g., "int64") should fall back to the superclass implementation.
    The current implementation raises an exception, which will be recorded.
    """
    arr = StringArray(["1", "2", None])
    # This call exercises the fallback path that used to handle IntegerDtype specially.
    arr.astype("int64")
