import pandas as pd
import numpy as np


def test_categorical_eq_mask():
    """Exercise the branch where a mask of missing codes is applied for ``__eq__``.
    The mask is triggered because both Categorical objects contain ``NaN``
    (represented internally as a code of ``-1``). The commit changes the
    handling of this mask, so we simply invoke the operation and record the
    result.
    """
    # ``ordered=False`` ensures we take the unordered comparison path.
    cat1 = pd.Categorical([1, None, 2], categories=[1, 2], ordered=False)
    cat2 = pd.Categorical([1, 2, None], categories=[1, 2], ordered=False)
    # ``cat1 == cat2`` triggers the ``mask.any()`` block inside the
    # ``_cat_compare_op`` implementation.
    result = cat1 == cat2
    # Record the result (no assertions – the test harness records the value).
    _ = result


def test_categorical_ne_both_missing():
    """Exercise the branch where both operands have a missing value for ``__ne__``.
    Prior to the commit, a position where both codes were ``-1`` would be set
    to ``True``. After the commit the mask forces the result to ``False``.
    This test invokes the operation so the changed lines are executed.
    """
    cat1 = pd.Categorical([None, 1], categories=[1, 2], ordered=False)
    cat2 = pd.Categorical([None, 2], categories=[1, 2], ordered=False)
    # ``cat1 != cat2`` triggers the same mask handling logic.
    result = cat1 != cat2
    _ = result
