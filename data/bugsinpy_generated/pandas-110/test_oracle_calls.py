import pandas as pd
import pytest


def test_convert_slice_indexer_categorical_positional():
    """Ensure that a CategoricalIndex treats an integer slice as positional.

    Before the change, ``is_positional`` was ``False`` for categorical indexes,
    causing the slice to be converted via ``slice_indexer``. After the change it
    should be returned unchanged.
    """
    # Create a categorical index – it is *not* an integer index.
    idx = pd.CategoricalIndex(["a", "b", "c", "d"])
    # Slice using integer positions.
    sl = slice(0, 2)
    # Use a kind that does *not* trigger the special ``getitem`` branch.
    result = idx._convert_slice_indexer(sl, kind="loc")
    # The result should be the original slice object.
    assert result == sl
    # Also verify that the slice boundaries are preserved.
    assert result.start == 0 and result.stop == 2 and result.step is None


def test_maybe_cast_slice_bound_categorical_returns_label():
    """The overridden ``_maybe_cast_slice_bound`` was removed; the base
    implementation should now be used. For ``kind='loc'`` it must return the
    label unchanged.
    """
    idx = pd.CategoricalIndex(["x", "y", "z"])
    label = "y"
    # ``side`` is irrelevant for the ``loc`` case but required by the signature.
    result = idx._maybe_cast_slice_bound(label, side="right", kind="loc")
    assert result == label
