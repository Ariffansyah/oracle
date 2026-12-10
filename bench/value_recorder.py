"""Record the calls a test suite makes to the functions a commit changed.

Loaded into the BugsInPy container as a pytest plugin, so it has to run on the
pinned interpreters, 3.6 included: no `from __future__ import annotations`.

    ORACLE_TARGETS='{"pkg/mod.py": ["f", "__init__"]}' ORACLE_RECORD=/out/x.json \\
        python -m pytest -p value_recorder tests/

Per call it keeps the arguments on entry and on exit (a method that returns
None shows its effect on `self`), the return value, and the exception that
left the function. Values are kept as short reprs with memory addresses
masked, since an address differs between any two runs and says nothing about
behaviour. `bench/value_diff.py` compares the recordings.
"""
import dis
import json
import os
import re
import signal
import sys
import threading

try:
    import pytest
    _wrapper = pytest.hookimpl(hookwrapper=True)
except ImportError:     # the self-check imports this module without pytest
    def _wrapper(f):
        return f

KEEP = 50       # calls kept per (test, function); later ones are only counted
WIDTH = 300     # characters kept per value
_ADDR = re.compile(r"0x[0-9a-fA-F]{4,}")
_VARARGS, _VARKW = 0x04, 0x08
_LEAVE = {dis.opmap[n] for n in ("RETURN_VALUE", "RETURN_CONST", "YIELD_VALUE",
                                 "YIELD_FROM") if n in dis.opmap}
_YIELD_FROM = dis.opmap.get("YIELD_FROM")

_targets = {}   # path suffix -> set of function names
_where = {}     # co_filename -> (suffix, names) or None
_test = [""]
_calls = []
_counts = {}


def snap(v):
    try:
        if type(v).__repr__ is object.__repr__ and hasattr(v, "__dict__"):
            # the default repr is only an address; the attributes are the state
            s = "%s(%r)" % (type(v).__name__, sorted(vars(v).items()))
        else:
            s = repr(v)
    except Exception as e:
        s = "<repr raised %s>" % type(e).__name__
    return _ADDR.sub("0x?", s)[:WIDTH]


def _args(frame):
    co = frame.f_code
    n = (co.co_argcount + co.co_kwonlyargcount
         + bool(co.co_flags & _VARARGS) + bool(co.co_flags & _VARKW))
    loc = frame.f_locals
    return [[name, snap(loc[name])] for name in co.co_varnames[:n] if name in loc]


def _site(filename):
    if filename not in _where:
        path = filename.replace("\\", "/")
        _where[filename] = next(((s, names) for s, names in _targets.items()
                                 if path == s or path.endswith("/" + s)), None)
    return _where[filename]


def _store(func, entry, exit_, ret, exc):
    key = (_test[0], func)
    n = _counts.get(key, 0)
    _counts[key] = n + 1
    if n < KEEP:
        _calls.append({"t": key[0], "f": func, "i": n, "in": entry, "out": exit_,
                       "r": ret, "e": exc})


def _trace(frame, event, arg):
    if event != "call":
        return None
    site = _site(frame.f_code.co_filename)
    if site is None or frame.f_code.co_name not in site[1]:
        return None
    func = "%s:%s" % (site[0], frame.f_code.co_name)
    key = (_test[0], func)
    if _counts.get(key, 0) >= KEEP:
        # Past KEEP a call is only counted. Snapping it anyway repr'd luigi's
        # whole task table per set_status call, 200,000 tasks deep (luigi-14, -18).
        _counts[key] += 1
        return None
    entry = _args(frame)
    seen = [None]

    def local(frame, event, arg):
        if event == "exception":
            seen[0] = snap(arg[1])
        elif event == "return":
            # A frame left by an exception also reports `return None`. It
            # raised if an exception passed through and it did not stop on a
            # return or yield. Not the opcode alone: on 3.6 and 3.7 a `return`
            # inside `with`, `finally` or `except ... as` leaves from
            # END_FINALLY, so a function that catches an exception there and
            # then returns None is still recorded as raising it. `yield from`
            # both suspends and re-raises, so there the exception decides.
            op = frame.f_code.co_code[frame.f_lasti]
            raised = (seen[0] is not None and arg is None
                      and (op not in _LEAVE or op == _YIELD_FROM))
            _store(func, entry, _args(frame), None if raised else snap(arg),
                   (seen[0] or "<exception>") if raised else None)
        return local
    return local


def start(targets):
    _targets.update((path, set(names)) for path, names in targets.items())
    threading.settrace(_trace)
    sys.settrace(_trace)


def stop():
    sys.settrace(None)
    threading.settrace(None)
    return {"calls": _calls,
            "counts": [[t, f, n] for (t, f), n in sorted(_counts.items())]}


def pytest_configure(config):
    start(json.loads(os.environ.get("ORACLE_TARGETS") or "{}"))


def pytest_runtest_logstart(nodeid, location):
    _test[0] = nodeid


class TestTimeout(Exception):
    pass


def _alarm(signum, frame):
    raise TestTimeout("test ran past ORACLE_TEST_TIMEOUT")


@_wrapper
def pytest_runtest_protocol(item, nextitem):
    # Generated calls can block forever (`IOLoop.start()`). The alarm repeats
    # every second because a generated test may swallow the first one.
    limit = float(os.environ.get("ORACLE_TEST_TIMEOUT") or 0)
    if limit:
        signal.signal(signal.SIGALRM, _alarm)
        signal.setitimer(signal.ITIMER_REAL, limit, 1)
    try:
        yield
    finally:
        if limit:
            signal.setitimer(signal.ITIMER_REAL, 0)


def pytest_unconfigure(config):
    data = stop()
    out = os.environ.get("ORACLE_RECORD")
    if out:
        with open(out, "w") as fh:
            json.dump(data, fh)
    # luigi's server tests leave non-daemon processes that multiprocessing
    # joins at exit, forever, and that would hold their ports into the next run.
    # Daemon children are left to multiprocessing: an idle Pool worker holds the
    # task queue's lock, and killing it hangs the Pool's own teardown (tqdm-5).
    import multiprocessing
    for p in multiprocessing.active_children():
        if not p.daemon:
            try:
                os.kill(p.pid, signal.SIGKILL)
            except ProcessLookupError:  # exited since active_children() listed it
                pass
