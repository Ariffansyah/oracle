import os
import tempfile
import pickle
import warnings

import pandas as pd
import pandas._testing as testing
from pandas.io import pickle as pd_pickle

# Helper to compare pandas objects
def assert_equal(a, b):
    if isinstance(a, pd.DataFrame):
        pd.testing.assert_frame_equal(a, b)
    elif isinstance(a, pd.Series):
        pd.testing.assert_series_equal(a, b)
    else:
        assert a == b

def test_round_trip_pickle_default_path():
    """Exercise round_trip_pickle when path is None (default)."""
    df = pd.DataFrame({"a": range(3), "b": ["x", "y", "z"]})
    result = testing.round_trip_pickle(df)
    assert_equal(df, result)

def test_round_trip_pickle_explicit_path():
    """Exercise round_trip_pickle with an explicit temporary path.
    The file should be removed by ensure_clean after the call.
    """
    df = pd.DataFrame({"col": [1, 2, 3]})
    # Create a temporary file name without creating the file itself
    fd, path = tempfile.mkstemp(suffix=".pickle")
    os.close(fd)
    # Ensure the file does not exist before the call (ensure_clean will create it)
    if os.path.exists(path):
        os.remove(path)
    result = testing.round_trip_pickle(df, path)
    assert_equal(df, result)
    # After the context manager the file must be cleaned up
    assert not os.path.exists(path)

def test_to_pickle_and_read_pickle_default():
    """Round‑trip using pd.to_pickle / pd.read_pickle with default arguments."""
    ser = pd.Series([10, 20, 30], name="numbers")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as tmp:
        tmp_path = tmp.name
    try:
        pd.to_pickle(ser, tmp_path)
        loaded = pd.read_pickle(tmp_path)
        assert_equal(ser, loaded)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def test_to_pickle_negative_protocol():
    """Pass a negative protocol to trigger the fallback to HIGHEST_PROTOCOL."""
    obj = {"key": "value"}
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pkl") as tmp:
        tmp_path = tmp.name
    try:
        # Use a negative protocol; the function should replace it internally
        pd_pickle.to_pickle(obj, tmp_path, protocol=-1)
        # Load with the public read_pickle to verify the file is readable
        loaded = pd_pickle.read_pickle(tmp_path)
        assert loaded == obj
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def test_to_pickle_and_read_pickle_infer_compression():
    """Use a filename that implies gzip compression and let the functions infer it."""
    ser = pd.Series(["a", "b", "c"])
    # .gz suffix triggers gzip handling in get_handle
    with tempfile.NamedTemporaryFile(delete=False, suffix=".gz") as tmp:
        tmp_path = tmp.name
    try:
        pd_pickle.to_pickle(ser, tmp_path)  # compression defaults to "infer"
        loaded = pd_pickle.read_pickle(tmp_path)  # should also infer gzip
        assert_equal(ser, loaded)
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)

def test_read_pickle_invalid_path_raises():
    """Ensure read_pickle raises the same exception before and after the change.
    The function should raise FileNotFoundError for a non‑existent file.
    """
    non_existent = "non_existent_file_12345.pkl"
    try:
        pd_pickle.read_pickle(non_existent)
    except FileNotFoundError:
        pass
    else:
        raise AssertionError("read_pickle should raise FileNotFoundError for missing file")
