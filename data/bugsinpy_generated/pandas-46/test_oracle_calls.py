import pytest
import numpy as np
import pandas as pd
from pandas.core.reshape.util import cartesian_product
from pandas.core.indexes.multi import MultiIndex


def test_cartesian_product_type_error_nonlistlike():
    """Pass a non‑list‑like object to trigger the first TypeError."""
    with pytest.raises(TypeError):
        cartesian_product(42)  # int is not list‑like


def test_cartesian_product_type_error_element_not_listlike():
    """Pass a list whose first element is not list‑like to trigger the second TypeError."""
    with pytest.raises(TypeError):
        cartesian_product([1, [2, 3]])  # 1 is not list‑like


def test_cartesian_product_empty_input():
    """An empty outer list should return an empty list."""
    result = cartesian_product([])
    assert result == []


def test_cartesian_product_empty_factor():
    """When any factor is empty the branch ``cumprodX[-1] == 0`` is taken.
    The function should return a list of empty ndarrays with matching shapes.
    """
    result = cartesian_product([[1, 2], []])
    # Two factors → two output arrays, both empty
    assert isinstance(result, list) and len(result) == 2
    for arr in result:
        assert isinstance(arr, np.ndarray)
        assert arr.size == 0


def test_cartesian_product_normal_case():
    """Typical usage – compare with the documented example.
    This exercises the main loop that uses ``np.tile`` and ``np.repeat``.
    """
    result = cartesian_product([list('ABC'), [1, 2]])
    # Expected arrays
    expected0 = np.array(['A', 'A', 'B', 'B', 'C', 'C'], dtype='|S1')
    expected1 = np.array([1, 2, 1, 2, 1, 2])
    # ``values_from_object`` converts strings to arrays of bytes, matching the dtype above.
    np.testing.assert_array_equal(result[0], expected0)
    np.testing.assert_array_equal(result[1], expected1)


def test_multiindex_from_product_basic():
    """Call ``MultiIndex.from_product`` with a simple list of iterables.
    This runs the code path that invokes ``cartesian_product``.
    """
    mi = MultiIndex.from_product([[0, 1], ['a', 'b']])
    # Ensure the object is a MultiIndex and has the expected number of levels.
    assert isinstance(mi, pd.MultiIndex)
    assert mi.nlevels == 2


def test_multiindex_from_product_iterator_and_names():
    """Pass an iterator and rely on name inference.
    The iterator branch (``is_iterator``) should be exercised.
    """
    # Create iterables with a ``name`` attribute to test name inference.
    class NamedList(list):
        def __init__(self, data, name):
            super().__init__(data)
            self.name = name

    numbers = NamedList([0, 1, 2], name='number')
    colors = NamedList(['red', 'blue'], name='color')
    iterator = iter([numbers, colors])
    mi = MultiIndex.from_product(iterator)
    assert isinstance(mi, pd.MultiIndex)
    # Names should be inferred from the ``name`` attributes.
    assert mi.names == ['number', 'color']
