import pandas as pd
import numpy as np

# Tests for the changes in pandas._testing.assert_series_equal

def test_assert_series_equal_categorical_basic():
    """Assert that two identical categorical Series compare equal.
    This exercises the call to ``assert_categorical_equal`` without the
    ``check_category_order`` argument that was removed in the commit.
    """
    left = pd.Series(pd.Categorical([1, 2, 1], categories=[1, 2, 3]))
    right = pd.Series(pd.Categorical([1, 2, 1], categories=[1, 2, 3]))
    # Should not raise an AssertionError
    pd._testing.assert_series_equal(left, right)


def test_assert_series_equal_categorical_different_order():
    """Assert that categorical Series with different category order still compare equal.
    The removed ``check_category_order`` parameter means order is ignored.
    """
    left = pd.Series(pd.Categorical([1, 2, 1], categories=[1, 2, 3]))
    right = pd.Series(pd.Categorical([1, 2, 1], categories=[3, 2, 1]))
    pd._testing.assert_series_equal(left, right)

# Tests for the changes in pandas.core.arrays.categorical.Categorical.replace

def test_categorical_replace_value_in_categories():
    """Replace a category with another existing category.
    This triggers the branch where ``value`` is already in ``categories``.
    """
    cat = pd.Categorical([1, 2, 1, 3], categories=[1, 2, 3])
    new = cat.replace(1, 2)  # default inplace=False
    # After replacement, category ``1`` is removed and its values become ``2``
    assert isinstance(new, pd.Categorical)
    assert list(new.categories) == [2, 3]
    assert list(new) == [2, 2, 2, 3]


def test_categorical_replace_value_not_in_categories():
    """Replace a category with a new value not present in categories.
    This triggers the ``else`` branch that renames the category.
    """
    cat = pd.Categorical([1, 2, 1, 3], categories=[1, 2, 3])
    new = cat.replace(2, 5)
    assert list(new.categories) == [1, 5, 3]
    assert list(new) == [1, 5, 1, 3]


def test_categorical_replace_to_na():
    """Replace a category with ``NaN`` which should remove the category.
    This exercises the ``isna(value)`` branch.
    """
    cat = pd.Categorical([1, 2, 3], categories=[1, 2, 3])
    new = cat.replace(3, np.nan)
    # Category ``3`` should be removed
    assert 3 not in new.categories
    assert list(new.categories) == [1, 2]
    # The third element should be a missing value
    assert pd.isna(new[2])
