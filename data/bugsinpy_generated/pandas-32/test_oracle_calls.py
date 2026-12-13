import io
import os
import tempfile
import pytest
from unittest.mock import patch

# Import the module containing XportReader
from pandas.io.sas import sas_xport


def test_init_with_path():
    """Pass a filesystem path (string) to XportReader.
    The constructor should open the file in binary mode and then call
    ``_read_header``. We patch ``_read_header`` to avoid parsing real XPORT
    content.
    """
    # Create an empty temporary file on disk
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        path = tmp.name
    try:
        # Patch the private method that reads the header so the test runs fast
        with patch.object(sas_xport.XportReader, "_read_header", lambda self: None):
            reader = sas_xport.XportReader(path)
        # The underlying buffer should be a binary file object
        assert not reader.filepath_or_buffer.closed
        # Clean up the opened file handle
        reader.filepath_or_buffer.close()
    finally:
        os.remove(path)


def test_init_with_file_like_encodable():
    """Pass a file‑like object whose ``read`` returns a *str* that can be
    encoded with the default ISO‑8859‑1 encoding. The constructor should encode
    the string, wrap it in a ``BytesIO`` and not raise.
    """
    class DummyFile:
        def read(self):
            return "hello world"  # pure ASCII, encodable

    dummy = DummyFile()
    with patch.object(sas_xport.XportReader, "_read_header", lambda self: None):
        reader = sas_xport.XportReader(dummy)
    # The internal BytesIO should contain the encoded bytes
    assert isinstance(reader.filepath_or_buffer, io.BytesIO)
    assert reader.filepath_or_buffer.getvalue() == b"hello world"
    reader.filepath_or_buffer.close()


def test_init_with_file_like_unencodable():
    """Pass a file‑like object whose ``read`` returns a *str* containing a
    character that cannot be encoded with ISO‑8859‑1. The ``encode`` call will
    raise ``UnicodeEncodeError`` which is caught, leaving the original ``str``.
    ``BytesIO`` then receives a ``str`` and raises ``TypeError``. The test
    confirms that this exception propagates.
    """
    class DummyFile:
        def read(self):
            return "price €"  # Euro sign is not in ISO‑8859‑1

    dummy = DummyFile()
    with patch.object(sas_xport.XportReader, "_read_header", lambda self: None):
        with pytest.raises(TypeError):
            sas_xport.XportReader(dummy)
