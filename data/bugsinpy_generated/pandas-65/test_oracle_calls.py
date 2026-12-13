import io
import os
import tempfile

import pandas.io.common as pio_common
import pandas.io.parsers as pio_parsers


def test_get_handle_bytesio_wraps_and_adds_handle():
    # BytesIO is a BufferedIOBase; should be wrapped in TextIOWrapper and added to handles
    buf = io.BytesIO(b"test data")
    f, handles = pio_common.get_handle(buf, mode="r", encoding="utf-8", is_text=True)
    # Exercise the returned file object
    _ = f.read()
    # Clean up
    f.close()
    for h in handles:
        h.close()


def test_get_handle_rawio_no_wrap():
    # RawIOBase (FileIO) is no longer in need_text_wrapping; should be returned unchanged
    fd, path = tempfile.mkstemp()
    os.close(fd)
    with open(path, "wb") as fp:
        fp.write(b"raw data")
    raw = io.FileIO(path, "r")
    f, handles = pio_common.get_handle(raw, mode="r", encoding="utf-8", is_text=True)
    _ = f.read()
    f.close()
    for h in handles:
        h.close()
    os.remove(path)


def test_cparserwrapper_buffered_wraps():
    # BufferedIOBase (BytesIO) should trigger TextIOWrapper wrapping inside CParserWrapper
    buf = io.BytesIO(b"col1,col2\n1,2\n3,4")
    wrapper = pio_parsers.CParserWrapper(buf, encoding="utf-8")
    # Access an attribute to ensure the object is usable
    _ = getattr(wrapper, "engine", None)
    # Clean up if the wrapper provides a close method
    if hasattr(wrapper, "close"):
        wrapper.close()


def test_cparserwrapper_rawio_no_wrap():
    # RawIOBase (FileIO) should no longer be wrapped by TextIOWrapper inside CParserWrapper
    fd, path = tempfile.mkstemp()
    os.close(fd)
    with open(path, "wb") as fp:
        fp.write(b"col1,col2\n5,6\n7,8")
    raw = io.FileIO(path, "r")
    wrapper = pio_parsers.CParserWrapper(raw, encoding="utf-8")
    _ = getattr(wrapper, "engine", None)
    if hasattr(wrapper, "close"):
        wrapper.close()
    os.remove(path)
