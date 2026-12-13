import math
from tornado.ioloop import PeriodicCallback, IOLoop

def make_periodic(callback_time_ms=1000):
    """Create a PeriodicCallback with its own IOLoop.

    The IOLoop is not started; it is only needed so that the PeriodicCallback
    can be instantiated without touching global state.
    """
    loop = IOLoop()
    pc = PeriodicCallback(lambda: None, callback_time_ms, io_loop=loop)
    return pc, loop


def test_update_next_advances_when_past():
    pc, loop = make_periodic()
    try:
        # Situation where the stored timeout is behind the current time.
        pc._next_timeout = 10.0
        current_time = 12.0  # greater than _next_timeout
        pc._update_next(current_time)
        # callback_time = 1000 ms → 1.0 s, so we expect:
        #   floor((12‑10)/1) + 1 = 3  →  _next_timeout becomes 10 + 3*1 = 13.
        assert math.isclose(pc._next_timeout, 13.0, rel_tol=1e-9)
    finally:
        loop.close()


def test_update_next_no_change_when_future():
    pc, loop = make_periodic()
    try:
        # Situation where the stored timeout is ahead of the current time.
        pc._next_timeout = 15.0
        current_time = 12.0  # less than _next_timeout
        pc._update_next(current_time)
        # No change should happen because the condition is false.
        assert math.isclose(pc._next_timeout, 15.0, rel_tol=1e-9)
    finally:
        loop.close()
