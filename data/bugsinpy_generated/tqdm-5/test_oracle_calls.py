import io
import sys
import builtins
import types

import pytest

# Import the module under test
from tqdm import _tqdm as tmod

# Helper dummy file that mimics a TTY for tqdm
class DummyFile(io.StringIO):
    def isatty(self):
        return True

    def flush(self):
        # StringIO already has flush, but we keep it for clarity
        super().flush()

# ---------------------------------------------------------------------------
# Test TqdmWarning.__init__ with a custom fp_write callable
def test_tqdm_warning_fp_write():
    captured = []

    def fp_write(s):
        captured.append(s)

    # When fp_write is provided, the warning should be written via it
    warning = tmod.TqdmWarning("test message", fp_write=fp_write)
    # The warning instance itself is still a Warning subclass
    assert isinstance(warning, Warning)
    # The captured output should contain a leading newline, the class name,
    # a colon, the message (without trailing whitespace) and a final newline
    expected = "\n" + tmod.TqdmWarning.__name__ + ": test message\n"
    assert captured == [expected]

    # When fp_write is None, the base Warning constructor should be used
    warning2 = tmod.TqdmWarning("another message")
    assert isinstance(warning2, Warning)
    assert str(warning2) == "another message"

# ---------------------------------------------------------------------------
# Test TqdmDefaultWriteLock.__init__ with different global lock states
def test_tqdm_default_write_lock_variants():
    # Ensure the globals exist in the module
    original_mp = getattr(tmod, "mp_lock", None)
    original_th = getattr(tmod, "th_lock", None)

    try:
        # Case 1: only mp_lock is set
        tmod.mp_lock = object()
        tmod.th_lock = None
        lock1 = tmod.TqdmDefaultWriteLock()
        assert lock1.locks == [tmod.mp_lock]

        # Case 2: both locks are set
        tmod.mp_lock = object()
        tmod.th_lock = object()
        lock2 = tmod.TqdmDefaultWriteLock()
        # Order is preserved as defined in the list comprehension
        assert lock2.locks == [tmod.mp_lock, tmod.th_lock]

        # Case 3: neither lock is set – the list should be empty
        tmod.mp_lock = None
        tmod.th_lock = None
        lock3 = tmod.TqdmDefaultWriteLock()
        assert lock3.locks == []
    finally:
        # Restore original globals to avoid side‑effects for other tests
        tmod.mp_lock = original_mp
        tmod.th_lock = original_th

# ---------------------------------------------------------------------------
# Test tqdm.__init__ – the moved total‑detection block
def test_tqdm_total_detection_success():
    # An iterable with a reliable __len__
    iterable = [1, 2, 3, 4]
    dummy_file = DummyFile()
    bar = tmod.tqdm(iterable=iterable, total=None, file=dummy_file, disable=False)
    try:
        # After init, total should be the length of the iterable
        assert bar.total == len(iterable)
    finally:
        # Clean up the progress bar to avoid leaking instances
        bar.close()


def test_tqdm_total_detection_failure():
    # A generator has no __len__ – len() raises TypeError
    iterable = (i for i in range(5))
    dummy_file = DummyFile()
    bar = tmod.tqdm(iterable=iterable, total=None, file=dummy_file, disable=False)
    try:
        # When len() fails, total should stay None
        assert bar.total is None
    finally:
        bar.close()
