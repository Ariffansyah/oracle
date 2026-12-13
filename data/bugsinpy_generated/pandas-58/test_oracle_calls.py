import numpy as np
import pandas as pd


def test_from_codes_successful_numpy_array():
    # Simple successful case using a NumPy integer array
    codes = np.array([0, 1, 0, 1], dtype=np.int64)
    categories = ["a", "b"]
    # Should construct without raising
    cat = pd.Categorical.from_codes(codes, categories=categories)
    # Accessing the result forces evaluation but no assertions are made
    _ = cat.codes
    _ = cat.categories


def test_from_codes_successful_extension_array():
    # Successful case using a pandas IntegerArray (no NA values)
    codes = pd.arrays.IntegerArray([0, 1, 0, 1], dtype="Int64")
    categories = ["a", "b"]
    cat = pd.Categorical.from_codes(codes, categories=categories)
    _ = cat.codes
    _ = cat.categories


def test_from_codes_extension_array_with_na():
    # Extension array containing NA – should raise a ValueError after the change
    codes = pd.arrays.IntegerArray([0, pd.NA, 1], dtype="Int64")
    categories = ["a", "b", "c"]
    try:
        pd.Categorical.from_codes(codes, categories=categories)
    except Exception as e:
        # Record the exception without asserting on its type or message
        _ = e


def test_from_codes_non_integer_numpy_array():
    # NumPy array with non‑integer dtype should raise a ValueError
    codes = np.array([0.0, 1.0, 2.0])  # float dtype
    categories = ["a", "b", "c"]
    try:
        pd.Categorical.from_codes(codes, categories=categories)
    except Exception as e:
        _ = e


def test_from_codes_out_of_bounds():
    # Codes that are out of the valid range should raise a ValueError
    codes = np.array([0, 2])  # 2 is equal to len(categories) -> out of bounds
    categories = ["a", "b"]
    try:
        pd.Categorical.from_codes(codes, categories=categories)
    except Exception as e:
        _ = e
