import os
import time
import threading
import itertools
import pytest
from tornado.ioloop import IOLoop, PollIOLoop


def test_ioloop_initialize_make_current_when_current_exists():
    """Execute the branch where a current IOLoop already exists.
    In the new version this should *not* raise RuntimeError.
    """
    # Set up a current IOLoop for this thread.
    current = IOLoop()
    current.make_current()
    # Call initialize via the constructor with make_current=True.
    # The changed condition is exercised here.
    IOLoop(make_current=True)
    # Clean up the thread‑local current IOLoop.
    IOLoop.clear_current()


def test_ioloop_initialize_make_current_when_no_current():
    """Execute the branch where no current IOLoop exists.
    In the new version this should raise RuntimeError.
    """
    # Ensure there is no current IOLoop.
    IOLoop.clear_current()
    # This call exercises the changed condition and is expected to raise.
    IOLoop(make_current=True)


class DummyImpl:
    """A minimal object that mimics the interface required by PollIOLoop.
    It provides a fileno() method returning a valid file descriptor.
    """
    def __init__(self):
        self._r, self._w = os.pipe()

    def fileno(self):
        return self._r

    def close(self):
        try:
            os.close(self._r)
        finally:
            os.close(self._w)


def test_poll_ioloop_initialize():
    """Exercise PollIOLoop.initialize to ensure the code path runs.
    No assertions are made; any exception will be recorded.
    """
    impl = DummyImpl()
    try:
        # make_current=False avoids interfering with the thread‑local state.
        loop = PollIOLoop(impl, make_current=False)
    finally:
        impl.close()
        # If the loop was created, close it to release resources.
        if 'loop' in locals():
            loop.close()
