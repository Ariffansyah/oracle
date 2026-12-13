import pandas as pd
import numpy as np


def test_categorical_contains_nan():
    # Categorical with a NaN value
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2, 3], ordered=False)
    # Trigger the NaN branch of __contains__
    _ = cat.__contains__(np.nan)


def test_categorical_contains_non_nan():
    cat = pd.Categorical([1, np.nan, 2], categories=[1, 2, 3], ordered=False)
    # Trigger the regular branch (hash not used here)
    _ = cat.__contains__(1)


def test_categorical_index_contains_nan():
    # CategoricalIndex with a NaN value
    idx = pd.CategoricalIndex([1, np.nan, 2], categories=[1, 2, 3], ordered=False)
    # Trigger the NaN branch of __contains__
    _ = idx.__contains__(np.nan)


def test_categorical_index_contains_non_nan():
    idx = pd.CategoricalIndex([1, np.nan, 2], categories=[1, 2, 3], ordered=False)
    # Trigger the hash(key) line and the regular contains logic
    _ = idx.__contains__(1)
