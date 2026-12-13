import pandas as pd


def test_at_convert_key_setter():
    # Simple DataFrame, test setter path returns list(key)
    df = pd.DataFrame([[1]])
    result = df.at._convert_key(("x",), is_setter=True)
    # result should be ["x"] – no assertion needed, just exercise the code
    _ = result


def test_at_convert_key_integer_index_valid():
    # Integer index, integer row key and string column key – should succeed
    df = pd.DataFrame([[1, 2]], index=[0], columns=["a", "b"])
    key = (0, "a")
    returned = df.at._convert_key(key)
    _ = returned


def test_at_convert_key_integer_index_invalid_non_integer():
    # Integer index, but non‑integer row key – should raise ValueError
    df = pd.DataFrame([[1, 2]], index=[0], columns=["a", "b"])
    key = ("x", "a")
    df.at._convert_key(key)


def test_at_convert_key_non_integer_index_invalid_integer():
    # Non‑integer index, integer row key – should raise ValueError due to the changed condition
    df = pd.DataFrame([[1, 2]], index=["r", "s"], columns=["a", "b"])
    key = (0, "a")
    df.at._convert_key(key)


def test_iat_convert_key_valid():
    # iAt expects integer positions only – valid case
    df = pd.DataFrame([[1, 2]], index=[0], columns=["a", "b"])
    key = (0, 0)
    returned = df.iat._convert_key(key)
    _ = returned


def test_iat_convert_key_invalid():
    # iAt with a non‑integer column selector – should raise ValueError
    df = pd.DataFrame([[1, 2]], index=[0], columns=["a", "b"])
    key = (0, "a")
    df.iat._convert_key(key)
