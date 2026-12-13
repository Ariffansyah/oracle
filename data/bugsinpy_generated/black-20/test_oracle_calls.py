import io
import sys
import tempfile
from pathlib import Path
from contextlib import redirect_stdout

import black
from black import format_file_in_place, WriteBack

# Helper to monkey‑patch black.format_file_contents and black.diff for deterministic behaviour
def _patch_black(monkey_patch=True):
    """Replace heavy formatting functions with simple stubs.

    The stubs guarantee that the source content is considered changed so that the
    DIFF branch is exercised. They also produce a predictable diff string.
    """
    # Save originals so they can be restored later if needed
    original_format = black.format_file_contents
    original_diff = black.diff

    def dummy_format_file_contents(src_contents: str, *, line_length: int, fast: bool):  # noqa: D401
        """Return a modified version of *src_contents*.

        The implementation simply appends a newline, ensuring the content differs
        from the original.
        """
        return src_contents + "\n"

    def dummy_diff(src_contents: str, dst_contents: str, src_name: str, dst_name: str) -> str:
        """Return a deterministic diff string using the supplied file names."""
        return f"--- {src_name}\n+++ {dst_name}\n"

    black.format_file_contents = dummy_format_file_contents  # type: ignore[attr-defined]
    black.diff = dummy_diff  # type: ignore[attr-defined]

    # Return a callable that restores the original functions
    def restore():
        black.format_file_contents = original_format  # type: ignore[attr-defined]
        black.diff = original_diff  # type: ignore[attr-defined]

    return restore


def test_format_file_in_place_diff_without_lock(tmp_path: Path):
    """Exercise the DIFF branch where ``write_back`` is ``WriteBack.DIFF``.

    The test patches ``format_file_contents`` and ``diff`` so that the function
    always reaches the diff‑generation code path. No lock object is supplied.
    """
    restore = _patch_black()
    try:
        # Create a temporary source file with some content.
        src_file = tmp_path / "example.py"
        src_file.write_text("print('original')", encoding="utf-8")

        # Capture stdout to avoid polluting test output.
        captured = io.StringIO()
        with redirect_stdout(captured):
            result = format_file_in_place(
                src=src_file,
                line_length=88,
                fast=False,
                write_back=WriteBack.DIFF,
                lock=None,
            )
        # The function should report that a change was made.
        assert result is True
        # The captured stdout should contain the dummy diff string.
        assert "---" in captured.getvalue()
    finally:
        restore()


def test_format_file_in_place_diff_with_lock(tmp_path: Path):
    """Exercise the DIFF branch with a custom lock object.

    A minimal lock implementation records calls to ``acquire`` and ``release``
    so that the test can verify the lock handling logic without involving real
    multiprocessing primitives.
    """
    restore = _patch_black()
    try:
        class DummyLock:
            def __init__(self):
                self.acquire_calls = 0
                self.release_calls = 0

            def acquire(self):
                self.acquire_calls += 1

            def release(self):
                self.release_calls += 1

        lock = DummyLock()

        src_file = tmp_path / "locked.py"
        src_file.write_text("print('locked')", encoding="utf-8")

        captured = io.StringIO()
        with redirect_stdout(captured):
            result = format_file_in_place(
                src=src_file,
                line_length=80,
                fast=True,
                write_back=WriteBack.DIFF,
                lock=lock,
            )
        assert result is True
        # Ensure the lock was used exactly once for acquire and release.
        assert lock.acquire_calls == 1
        assert lock.release_calls == 1
    finally:
        restore()
