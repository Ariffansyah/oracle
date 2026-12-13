import pytest
import pandas as pd
from pandas.core.dtypes.dtypes import CategoricalDtype


def test_non_categorical_dtype_no_extra():
    """Pass a non‑CategoricalDtype object as ``dtype`` without ``categories`` or ``ordered``.
    Before the commit this raised a ``ValueError``; after the commit it should return the object unchanged.
    """
    non_cat_dtype = object()
    # The call should complete without raising an exception in the post‑commit version.
    result = CategoricalDtype._from_values_or_dtype(dtype=non_cat_dtype)
    # No assertions – the test harness records ``result`` and any exception.
    _ = result


def test_non_categorical_dtype_with_categories_raises():
    """Provide ``categories`` together with a non‑CategoricalDtype ``dtype``.
    This path raises ``ValueError`` both before and after the change because the
    function validates that ``categories``/``ordered`` cannot be used with an explicit ``dtype``.
    """
    non_cat_dtype = object()
    with pytest.raises(ValueError):
        CategoricalDtype._from_values_or_dtype(categories=["a", "b"], dtype=non_cat_dtype)


def test_string_category_dtype():
    """Use the string ``"category"`` as ``dtype``.
    The function should construct a ``CategoricalDtype`` from the supplied
    ``categories`` and ``ordered`` values.
    """
    result = CategoricalDtype._from_values_or_dtype(
        dtype="category", categories=["x", "y"], ordered=True
    )
    _ = result


def test_values_is_categorical():
    """Pass a pandas ``Categorical`` as ``values`` when ``dtype`` is ``None``.
    The function should return the dtype of the categorical, possibly overridden
    by ``categories``/``ordered`` if they are provided (they are not here).
    """
    cat = pd.Categorical(["a", "b", "a"], categories=["a", "b"], ordered=False)
    result = CategoricalDtype._from_values_or_dtype(values=cat)
    _ = result


def test_dtype_is_categoricaldtype_instance():
    """Pass an existing ``CategoricalDtype`` instance as ``dtype``.
    The function should return the same instance unchanged.
    """
    dtype_inst = CategoricalDtype(["a", "b"], ordered=True)
    result = CategoricalDtype._from_values_or_dtype(dtype=dtype_inst)
    _ = result
