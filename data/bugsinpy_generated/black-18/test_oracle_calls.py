import io
import sys
import tempfile
from pathlib import Path

import black
from black import WriteBack, FileMode, NothingChanged

# Helper dummy lock to track acquire/release calls
class DummyLock:
    def __init__(self):
        self.acquired = False
        self.released = False

    def acquire(self):
        self.acquired = True

    def release(self):
        self.released = True


def test_format_file_in_place_write_back_yes(monkeypatch):
    # Create a temporary python file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as tmp:
        tmp_path = Path(tmp.name)
        tmp.write("x=1\n")
    # Stub format_file_contents to return a reformatted version
    def fake_format(src, line_length, fast, mode):
        return "x = 1\n"
    monkeypatch.setattr(black, "format_file_contents", fake_format)
    # Run the function
    changed = black.format_file_in_place(
        src=tmp_path,
        line_length=88,
        fast=False,
        write_back=WriteBack.YES,
        mode=FileMode.AUTO_DETECT,
        lock=None,
    )
    assert changed is True
    # Verify the file now contains the formatted content
    assert tmp_path.read_text(encoding="utf-8") == "x = 1\n"
    # Clean up
    tmp_path.unlink()


def test_format_file_in_place_write_back_diff_with_lock(monkeypatch):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w", encoding="utf-8") as tmp:
        tmp_path = Path(tmp.name)
        tmp.write("x=1\n")
    def fake_format(src, line_length, fast, mode):
        return "x = 1\n"
    monkeypatch.setattr(black, "format_file_contents", fake_format)
    # Capture stdout
    captured_stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", captured_stdout)
    lock = DummyLock()
    changed = black.format_file_in_place(
        src=tmp_path,
        line_length=88,
        fast=False,
        write_back=WriteBack.DIFF,
        mode=FileMode.AUTO_DETECT,
        lock=lock,
    )
    assert changed is True
    # Ensure lock was used
    assert lock.acquired is True
    assert lock.released is True
    # The diff output should contain the original and formatted snippets
    output = captured_stdout.getvalue()
    assert "original" in output and "formatted" in output
    tmp_path.unlink()


def test_format_stdin_to_stdout_yes(monkeypatch):
    # Prepare fake stdin
    fake_stdin = io.StringIO("x=1\n")
    monkeypatch.setattr(sys, "stdin", fake_stdin)
    # Capture stdout
    captured_stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", captured_stdout)
    # Stub formatter
    def fake_format(src, line_length, fast, mode):
        return "x = 1\n"
    monkeypatch.setattr(black, "format_file_contents", fake_format)
    changed = black.format_stdin_to_stdout(
        line_length=88,
        fast=False,
        write_back=WriteBack.YES,
        mode=FileMode.AUTO_DETECT,
    )
    assert changed is True
    assert captured_stdout.getvalue() == "x = 1\n"


def test_format_stdin_to_stdout_diff(monkeypatch):
    fake_stdin = io.StringIO("x=1\n")
    monkeypatch.setattr(sys, "stdin", fake_stdin)
    captured_stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", captured_stdout)
    def fake_format(src, line_length, fast, mode):
        return "x = 1\n"
    monkeypatch.setattr(black, "format_file_contents", fake_format)
    changed = black.format_stdin_to_stdout(
        line_length=88,
        fast=False,
        write_back=WriteBack.DIFF,
        mode=FileMode.AUTO_DETECT,
    )
    assert changed is True
    output = captured_stdout.getvalue()
    assert "original" in output and "formatted" in output


def test_lib2to3_parse_newline_handling():
    # Source without trailing newline but containing CRLF inside first 1024 chars
    src = "a = 1\r\nb = 2"
    node = black.lib2to3_parse(src)
    # The function should return a lib2to3 Node (or subclass)
    from lib2to3.pytree import Node as LibNode
    assert isinstance(node, LibNode)


def test_lib2to3_parse_error():
    # Invalid Python source should raise ValueError with location info
    src = "def"
    try:
        black.lib2to3_parse(src)
    except ValueError as exc:
        msg = str(exc)
        assert "Cannot parse" in msg
        assert ":" in msg  # line:column part
    else:
        raise AssertionError("ValueError was not raised for invalid source")
