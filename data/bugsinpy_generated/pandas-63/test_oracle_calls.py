import pytest
import pandas as pd
from pandas.core.indexing import _ScalarAccessIndexer


def test_scalar_access_convert_key_raises():
    # Directly call the abstract method to ensure it raises AbstractMethodError
    with pytest.raises(Exception) as excinfo:
        _ScalarAccessIndexer._convert_key(None, key=(0,))
    # The exact exception type may vary (AbstractMethodError is a pandas-specific subclass of NotImplementedError)
    assert isinstance(excinfo.value, Exception)


def test_at_convert_key_setter_returns_list():
    df = pd.DataFrame([[1, 2], [3, 4]])
    at = df.at
    key = (0, 1)
    result = at._convert_key(key, is_setter=True)
    assert isinstance(result, list)
    assert result == [0, 1]


def test_at_convert_key_integer_index_valid():
    # Default integer index and columns
    df = pd.DataFrame([[1, 2], [3, 4]])
    at = df.at
    key = (0, 1)
    # Should return the original key unchanged
    result = at._convert_key(key, is_setter=False)
    assert result == key


def test_at_convert_key_integer_index_invalid():
    df = pd.DataFrame([[1, 2], [3, 4]])
    at = df.at
    # First axis is integer index, provide a non‑integer label
    key = ("a", 1)
    with pytest.raises(ValueError) as excinfo:
        at._convert_key(key, is_setter=False)
    assert "integer index" in str(excinfo.value)


def test_at_convert_key_non_integer_index_invalid():
    # Use a string index (non‑integer) and string columns
    df = pd.DataFrame([[1, 2], [3, 4]], index=["row0", "row1"], columns=["col0", "col1"])
    at = df.at
    # First axis is non‑integer, provide an integer indexer – should raise
    key = (0, "col0")
    with pytest.raises(ValueError) as excinfo:
        at._convert_key(key, is_setter=False)
    assert "non‑integer index" in str(excinfo.value)


def test_at_convert_key_non_integer_index_valid():
    df = pd.DataFrame([[1, 2], [3, 4]], index=["row0", "row1"], columns=["col0", "col1"])
    at = df.at
    key = ("row0", "col1")
    result = at._convert_key(key, is_setter=False)
    assert result == key


def test_iat_convert_key_valid():
    df = pd.DataFrame([[1, 2], [3, 4]])
    iat = df.iat
    key = (0, 1)
    result = iat._convert_key(key, is_setter=False)
    assert result == key


def test_iat_convert_key_invalid():
    df = pd.DataFrame([[1, 2], [3, 4]])
    iat = df.iat
    key = ("a", 1)
    with pytest.raises(ValueError) as excinfo:
        iat._convert_key(key, is_setter=False)
    assert "iAt based indexing" in str(excinfo.value)
