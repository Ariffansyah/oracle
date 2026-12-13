import io
import pandas as pd
from pandas.io.json._json import read_json


def test_read_json_default_encoding_none():
    """Call read_json with default encoding (None) using a StringIO buffer.
    This exercises the code path where the removed default assignment would have
    set encoding to "utf-8". The function should still succeed or raise an
    exception that will be recorded by the test harness.
    """
    json_str = '{"col": [1, 2, 3]}'
    buffer = io.StringIO(json_str)
    # No explicit encoding argument; default is None.
    result = read_json(buffer)
    # Ensure the buffer is closed if read_json opened it.
    try:
        buffer.close()
    except Exception:
        pass
    # The result is a DataFrame; we do not assert anything.
    _ = result


def test_read_json_explicit_utf8_encoding():
    """Call read_json with an explicit UTF-8 encoding.
    This mirrors the behaviour before the commit where the default was set to
    "utf-8" when encoding was None.
    """
    json_str = '{"col": [4, 5, 6]}'
    buffer = io.StringIO(json_str)
    result = read_json(buffer, encoding="utf-8")
    try:
        buffer.close()
    except Exception:
        pass
    _ = result


def test_read_json_explicit_latin1_encoding():
    """Call read_json with a non‑UTF‑8 explicit encoding.
    This ensures that providing an explicit encoding still works after the
    removal of the default assignment.
    """
    # Use a string that can be encoded in latin‑1 without loss.
    json_str = '{"col": [7, 8, 9]}'
    buffer = io.StringIO(json_str)
    result = read_json(buffer, encoding="latin-1")
    try:
        buffer.close()
    except Exception:
        pass
    _ = result
