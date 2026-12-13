import pytest
import weakref
import functools
import collections

from tornado import gen
from tornado.concurrent import Future
from tornado.ioloop import IOLoop

# Helper to inspect callbacks added to a Future (Tornado's Future stores them in _callbacks)
def get_callbacks(fut):
    return getattr(fut, "_callbacks", [])

def test_return_init():
    r = gen.Return(123)
    assert r.value == 123

def test_waititerator_init_with_args():
    f1 = Future()
    f2 = Future()
    wi = gen.WaitIterator(f1, f2)
    # Ensure internal structures are set
    assert isinstance(wi._unfinished, dict)
    # Each future should have exactly one done callback added
    assert len(get_callbacks(f1)) == 1
    assert len(get_callbacks(f2)) == 1
    # The callback should be a functools.partial wrapping _done_callback
    cb = get_callbacks(f1)[0]
    assert isinstance(cb, functools.partial)
    # The first argument of the partial should be the bound method
    assert cb.func == wi._done_callback
    # The second argument should be a weakref to the iterator
    assert isinstance(cb.args[0], weakref.ReferenceType)
    assert cb.args[0]() is wi

def test_waititerator_init_with_kwargs():
    f1 = Future()
    f2 = Future()
    wi = gen.WaitIterator(a=f1, b=f2)
    assert isinstance(wi._unfinished, dict)
    # Keys should be the futures, values the original keys
    assert set(wi._unfinished.values()) == {"a", "b"}
    assert len(get_callbacks(f1)) == 1
    assert len(get_callbacks(f2)) == 1
    cb = get_callbacks(f2)[0]
    assert isinstance(cb, functools.partial)
    assert cb.func == wi._done_callback
    assert isinstance(cb.args[0], weakref.ReferenceType)
    assert cb.args[0]() is wi

def test_waititerator_next_returns_future():
    wi = gen.WaitIterator()
    nxt = wi.next()
    # Should be a Future (TracebackFuture subclass of Future)
    assert isinstance(nxt, Future)
    # The iterator should store the running future
    assert wi._running_future is nxt

def test_callback_init():
    cb = gen.Callback("mykey")
    assert cb.key == "mykey"

def test_wait_init():
    w = gen.Wait("anotherkey")
    assert w.key == "anotherkey"

def test_waitall_init():
    wa = gen.WaitAll(["k1", "k2"])
    assert wa.keys == ["k1", "k2"]

def test_yieldfuture_init():
    fut = Future()
    yf = gen.YieldFuture(fut)
    assert yf.future is fut
    # io_loop defaults to IOLoop.current()
    assert yf.io_loop is IOLoop.current()

def test_multi_init_with_dict():
    f = Future()
    yf = gen.YieldFuture(f)
    children = {"first": yf, "second": yf}
    m = gen.Multi(children)
    # keys should be the dict keys in order
    assert m.keys == ["first", "second"]
    # children should be a list of YieldPoints (the values)
    assert all(isinstance(c, gen.YieldPoint) for c in m.children)
    assert len(m.children) == 2
    # unfinished_children should contain both children
    assert m.unfinished_children == set(m.children)

def test_multi_init_with_list_and_future():
    f = Future()
    m = gen.Multi([f])
    # The future should have been wrapped into a YieldFuture
    assert len(m.children) == 1
    child = m.children[0]
    assert isinstance(child, gen.YieldFuture)
    assert child.future is f
    assert m.unfinished_children == {child}

def test_runner_init_simple_generator():
    # Simple generator that yields a completed future via YieldFuture
    def simple_gen():
        fut = Future()
        fut.set_result(10)
        # Yield a YieldFuture so Runner sees a YieldPoint
        result = yield gen.YieldFuture(fut)
        # Return a value (ignored for this test)
        return result

    gen_obj = simple_gen()
    # Prime the generator to get the first yielded value
    try:
        first = next(gen_obj)
    except StopIteration as e:
        pytest.fail(f"Generator stopped early: {e}")

    result_future = Future()
    # Instantiate Runner; it should handle the first yielded value without error
    runner = gen.Runner(gen_obj, result_future, first)
    # Verify that runner stored the generator and result future
    assert runner.gen is gen_obj
    assert runner.result_future is result_future
    # The runner should have an IOLoop instance
    assert isinstance(runner.io_loop, IOLoop)
