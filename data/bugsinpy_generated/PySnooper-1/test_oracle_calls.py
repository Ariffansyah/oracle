import io
import os
import tempfile
import inspect
import importlib

import pytest

# Import the functions/classes we need from the project
from pysnooper import tracer

# Helper to create a dummy frame object with the required attributes
class _DummyCode:
    def __init__(self, filename):
        self.co_filename = filename

class _DummyFrame:
    def __init__(self, globals_dict, filename):
        self.f_globals = globals_dict
        self.f_code = _DummyCode(filename)

def _reset_source_cache():
    """Clear the module‑level source cache so each test sees a fresh read."""
    tracer.source_cache.clear()

def test_get_source_from_frame_reads_bytes_and_detects_encoding():
    """Exercise the branch where the source is read as ``bytes`` and the
    encoding is detected from a coding comment. The commit changed the default
    encoding from ``utf-8`` to ``ascii`` – this test ensures the new path is
    executed.
    """
    _reset_source_cache()

    # Create a temporary file containing a coding comment and a non‑ASCII
    # character encoded in latin‑1.
    source_bytes = (
        b"# coding: latin-1\n"  # coding comment on the first line
        b"print('caf\xe9')\n"   # the word "café" encoded in latin‑1
    )
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        tf.write(source_bytes)
        tf_path = tf.name

    try:
        # Build a dummy frame that points to the temporary file. No loader is
        # provided, so ``get_source_from_frame`` will fall back to opening the
        # file directly.
        dummy_frame = _DummyFrame(globals_dict={}, filename=tf_path)
        source = tracer.get_source_from_frame(dummy_frame)

        # ``source`` should be a list of ``str`` objects, not ``bytes``.
        assert isinstance(source, list)
        assert all(isinstance(line, str) for line in source)
        # The first line should be the coding comment (as a string).
        assert source[0].startswith("# coding: latin-1")
        # The second line should contain the correctly decoded non‑ASCII
        # character.
        assert "café" in source[1]
    finally:
        os.unlink(tf_path)

def test_get_source_from_frame_returns_strings_when_source_is_already_str():
    """When the loader returns a list of strings, the ``bytes`` branch is not
    taken. This test forces that path to ensure the function still works.
    """
    _reset_source_cache()

    # Simulate a loader that returns source as a list of strings.
    class _FakeLoader:
        def get_source(self, module_name):
            return "line1\nline2"

    fake_globals = {
        "__loader__": _FakeLoader(),
        "__name__": "dummy_module",
    }
    dummy_frame = _DummyFrame(globals_dict=fake_globals, filename="dummy.py")
    source = tracer.get_source_from_frame(dummy_frame)

    assert isinstance(source, list)
    assert source == ["line1", "line2"]

def test_file_writer_write_respects_overwrite_flag_and_writes_text():
    """The commit removed the explicit ``encoding='utf-8'`` argument from the
    ``open`` call. This test verifies that writing still works for both the
    overwrite and append modes.
    """
    with tempfile.NamedTemporaryFile(delete=False, mode="w", encoding="utf-8") as tf:
        path = tf.name

    try:
        # First write with ``overwrite=True`` – the file should contain only the
        # new content.
        writer = tracer.FileWriter(path, overwrite=True)
        writer.write("first line")
        with open(path, "r", encoding="utf-8") as f:
            assert f.read() == "first line"

        # Second write with ``overwrite=False`` – the content should be appended.
        writer = tracer.FileWriter(path, overwrite=False)
        writer.write("second line")
        with open(path, "r", encoding="utf-8") as f:
            assert f.read() == "first linesecond line"
    finally:
        os.unlink(path)

def test_tracer_write_formats_output_using_prefix_and_calls_internal_write():
    """Ensure that ``Tracer.write`` formats the string with the instance's
    ``prefix`` and forwards it to the internal ``_write`` method. The commit did
    not modify this logic, but exercising the method guarantees that the test
    suite covers all changed call sites.
    """
    # Use an in‑memory buffer to capture the output.
    buffer = io.StringIO()
    # ``Tracer`` accepts ``output`` and ``prefix`` as keyword arguments.
    tr = tracer.Tracer(output=buffer, prefix=">>> ")
    # Call the public ``write`` method.
    tr.write("hello")
    # The buffer should now contain the formatted line followed by a newline.
    assert buffer.getvalue() == ">>> hello\n"
