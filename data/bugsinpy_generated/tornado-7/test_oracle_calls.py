import pytest
from concurrent.futures import ThreadPoolExecutor
from tornado.ioloop import IOLoop
import tornado.ioloop as ioloop_mod


def test_run_in_executor_with_explicit_executor():
    """Pass an explicit executor and verify the submitted function runs.
    This exercises the line that directly returns ``executor.submit``.
    """
    executor = ThreadPoolExecutor(max_workers=1)
    loop = IOLoop()
    try:
        future = loop.run_in_executor(executor, lambda: 123)
        assert future.result() == 123
    finally:
        executor.shutdown(wait=True)
        loop.close()


def test_run_in_executor_default_executor():
    """Call ``run_in_executor`` with ``executor=None`` so the IOLoop creates its
    own default executor. The test checks that the default executor is created
    and that the submitted function executes correctly.
    """
    loop = IOLoop()
    try:
        future = loop.run_in_executor(None, lambda: "hello")
        assert future.result() == "hello"
        # The default executor should now be stored on the loop instance.
        assert hasattr(loop, "_executor")
    finally:
        # Clean up the automatically created executor if it exists.
        if hasattr(loop, "_executor"):
            loop._executor.shutdown(wait=True)
        loop.close()


def test_run_in_executor_missing_threadpoolexecutor():
    """Simulate an environment where ``ThreadPoolExecutor`` is unavailable.
    The function should raise ``RuntimeError`` before attempting to submit.
    """
    # Preserve the original class to restore later.
    original_tp = ioloop_mod.ThreadPoolExecutor
    ioloop_mod.ThreadPoolExecutor = None
    loop = ioloop_mod.IOLoop()
    try:
        with pytest.raises(RuntimeError):
            loop.run_in_executor(None, lambda: None)
    finally:
        # Restore the original class and clean up.
        ioloop_mod.ThreadPoolExecutor = original_tp
        if hasattr(loop, "_executor"):
            loop._executor.shutdown(wait=True)
        loop.close()
