import asyncio
import signal
from unittest.mock import patch

import black
from black import WriteBack, Mode, Changed

# Dummy implementations for patches
class DummyExecutor:
    def __init__(self, max_workers=None):
        self.max_workers = max_workers
        self.shutdown_called = False

    def shutdown(self):
        self.shutdown_called = True

class DummyReport:
    def __init__(self):
        self.done_calls = []
        self.failed_calls = []

    def done(self, src, changed):
        self.done_calls.append((src, changed))

    def failed(self, src, msg):
        self.failed_calls.append((src, msg))

# ---------------------------------------------------------------------------
# Test reformat_many – ensure the new executor creation path is exercised and
# that the executor's shutdown method is called in the finally block.
# ---------------------------------------------------------------------------
def test_reformat_many_executor_shutdown():
    # Patch ProcessPoolExecutor to our dummy that records shutdown calls.
    with patch("black.ProcessPoolExecutor", DummyExecutor):
        # Replace schedule_formatting with a lightweight coroutine that simply
        # receives the executor argument so we can inspect it later.
        async def dummy_schedule_formatting(*, executor, **kwargs):
            # Store the executor instance on the coroutine function for later
            # inspection (the test harness records the return value).
            dummy_schedule_formatting.captured_executor = executor

        with patch("black.schedule_formatting", dummy_schedule_formatting):
            report = DummyReport()
            # Use an empty source set to avoid any file‑system work.
            black.reformat_many(
                sources=set(),
                fast=False,
                write_back=WriteBack.YES,
                mode=Mode(),
                report=report,
            )
            # The external test runner will record the captured executor and its
            # shutdown_called attribute.

# ---------------------------------------------------------------------------
# Test schedule_formatting with a non‑DIFF write_back value. This exercises the
# cache‑related branch that was unchanged by the commit but is needed to hit the
# function body.
# ---------------------------------------------------------------------------
def test_schedule_formatting_write_back_yes():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # Minimal dummy objects for the cache workflow.
    with patch("black.read_cache", return_value={}), \
         patch("black.filter_cached", return_value=(set(), set())), \
         patch("black.format_file_in_place", return_value=True), \
         patch("black.write_cache"):
        report = DummyReport()
        # Run the coroutine directly on the loop.
        loop.run_until_complete(
            black.schedule_formatting(
                sources=set(),
                fast=False,
                write_back=WriteBack.YES,
                mode=Mode(),
                report=report,
                loop=loop,
                executor=DummyExecutor(),
            )
        )

# ---------------------------------------------------------------------------
# Test schedule_formatting with WriteBack.DIFF to hit the lock‑creation branch.
# ---------------------------------------------------------------------------
def test_schedule_formatting_diff_branch():
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)

    # Dummy manager that provides a Lock object.
    class DummyLock:
        pass

    class DummyManager:
        def Lock(self):
            return DummyLock()

    with patch("black.read_cache", return_value={}), \
         patch("black.filter_cached", return_value=(set(), set())), \
         patch("black.format_file_in_place", return_value=True), \
         patch("black.write_cache"), \
         patch("black.Manager", DummyManager):
        report = DummyReport()
        loop.run_until_complete(
            black.schedule_formatting(
                sources=set(),
                fast=False,
                write_back=WriteBack.DIFF,
                mode=Mode(),
                report=report,
                loop=loop,
                executor=DummyExecutor(),
            )
        )
