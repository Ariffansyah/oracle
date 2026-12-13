import pytest
import numpy as np
import pandas as pd

# Tests for the changed behavior of Categorical.min and Categorical.max

def test_min_nonempty_skipna_true():
    # Categorical with a missing value (NaN) and ordered categories
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2], ordered=True)
    # skipna=True should ignore the NaN and return the minimum existing value
    result = cat.min(skipna=True)
    assert result == 1


def test_min_nonempty_skipna_false():
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2], ordered=True)
    # skipna=False should propagate NaN as the result
    result = cat.min(skipna=False)
    assert pd.isna(result)


def test_min_empty_raises():
    # Empty ordered categorical – the new implementation should raise a ValueError
    cat = pd.Categorical([], categories=[1, 2], ordered=True)
    with pytest.raises(ValueError):
        cat.min()


def test_max_nonempty_skipna_true():
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2], ordered=True)
    result = cat.max(skipna=True)
    assert result == 2


def test_max_nonempty_skipna_false():
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2], ordered=True)
    result = cat.max(skipna=False)
    assert pd.isna(result)


def test_max_empty_raises():
    cat = pd.Categorical([], categories=[1, 2], ordered=True)
    with pytest.raises(ValueError):
        cat.max()
