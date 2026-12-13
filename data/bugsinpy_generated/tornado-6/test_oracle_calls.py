import asyncio
import weakref
import sys

import pytest

# Import the Tornado modules we need to test.
from tornado import ioloop
from tornado.platform import asyncio as aio

# Helper to clean up the weakref.WeakKeyDictionary after each test.
def _clear_ioloop_mapping():
    # The mapping is a WeakKeyDictionary; we clear it to avoid cross‑test interference.
    ioloop.IOLoop._ioloop_for_asyncio.clear()

def test_base_async_ioloop_initialize():
    _clear_ioloop_mapping()
    loop = asyncio.new_event_loop()
    try:
        # Instantiate the BaseAsyncIOLoop directly.
        base = aio.BaseAsyncIOLoop()
        # Call the changed initialize method.
        base.initialize(loop)
        # Verify that the mapping now contains the loop pointing to our instance.
        assert ioloop.IOLoop._ioloop_for_asyncio.get(loop) is base
    finally:
        # Ensure the loop is closed to avoid resource warnings.
        if not loop.is_closed():
            loop.close()
        _clear_ioloop_mapping()

def test_base_async_ioloop_close():
    _clear_ioloop_mapping()
    loop = asyncio.new_event_loop()
    try:
        base = aio.BaseAsyncIOLoop()
        base.initialize(loop)
        # Add a dummy handler so that the close method iterates over handlers.
        fd = 0
        base.handlers[fd] = (object(), lambda: None)
        # Call the changed close method.
        base.close()
        # After close, the underlying asyncio loop should be closed.
        assert loop.is_closed()
    finally:
        if not loop.is_closed():
            loop.close()
        _clear_ioloop_mapping()

def test_async_iomainloop_initialize():
    _clear_ioloop_mapping()
    # AsyncIOMainLoop uses the current asyncio event loop.
    main_loop = aio.AsyncIOMainLoop()
    # Ensure there is a running asyncio loop for get_event_loop().
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        main_loop.initialize()
        # The mapping should contain the loop we just gave it.
        assert ioloop.IOLoop._ioloop_for_asyncio.get(loop) is main_loop
    finally:
        # Clean up.
        if not loop.is_closed():
            loop.close()
        asyncio.set_event_loop(None)
        _clear_ioloop_mapping()

def test_async_ioloop_initialize_success():
    _clear_ioloop_mapping()
    async_loop = aio.AsyncIOLoop()
    try:
        async_loop.initialize()
        # The instance should now have an asyncio_loop attribute.
        assert isinstance(async_loop.asyncio_loop, asyncio.AbstractEventLoop)
        # The mapping should contain the newly created loop.
        assert ioloop.IOLoop._ioloop_for_asyncio.get(async_loop.asyncio_loop) is async_loop
    finally:
        # Ensure proper shutdown.
        async_loop.close()
        _clear_ioloop_mapping()

def test_async_ioloop_initialize_exception(monkeypatch):
    _clear_ioloop_mapping()
    # Save the original method so we can restore it later.
    original_initialize = aio.BaseAsyncIOLoop.initialize

    def raising_initialize(self, asyncio_loop, **kwargs):  # pragma: no cover
        raise RuntimeError("forced failure")

    # Patch the BaseAsyncIOLoop.initialize to raise.
    aio.BaseAsyncIOLoop.initialize = raising_initialize
    async_loop = aio.AsyncIOLoop()
    created_loop = None
    try:
        # The AsyncIOLoop.initialize should propagate the exception and close the loop.
        with pytest.raises(RuntimeError):
            async_loop.initialize()
        # The loop that was created inside AsyncIOLoop.initialize is stored on the instance
        # even though initialization failed; we can retrieve it via the attribute.
        created_loop = getattr(async_loop, "asyncio_loop", None)
        # If the loop was created, it must be closed.
        if created_loop is not None:
            assert created_loop.is_closed()
    finally:
        # Restore the original method to avoid side effects on other tests.
        aio.BaseAsyncIOLoop.initialize = original_initialize
        if created_loop and not created_loop.is_closed():
            created_loop.close()
        _clear_ioloop_mapping()

def test_async_ioloop_close_current():
    _clear_ioloop_mapping()
    async_loop = aio.AsyncIOLoop()
    async_loop.initialize()
    # Mark the loop as the current one.
    async_loop.is_current = True
    # The close method should call clear_current before proceeding.
    async_loop.close()
    # After closing, the loop should no longer be current.
    assert not async_loop.is_current
    _clear_ioloop_mapping()
