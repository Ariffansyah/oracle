"""The value recorder, on the interpreters BugsInPy pins.

    for v in 3.6 3.7 3.8; do
        docker run --rm -v "$PWD":/w -w /w python:$v python test_value_recorder.py
    done
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "bench"))

import value_recorder as vr  # noqa: E402

SRC = '''
class Box:
    def __init__(self, n):
        self.n = n

    def grow(self):
        self.n += 1


def half(x):
    return x // 2


def check(x):
    if x < 0:
        raise ValueError("negative")
    return x


def guarded(x):
    try:
        return half(x)
    finally:
        pass


def recovers(x):
    try:
        check(x)
    except ValueError as e:
        return "fallback"
    return "fine"


def through_finally(x):
    try:
        check(x)
    finally:
        x = 0


def count(n):
    for i in range(n):
        yield i


def untraced(x):
    return x
'''

tmp = tempfile.mkdtemp()
os.makedirs(os.path.join(tmp, "pkg"))
for name, text in (("__init__.py", ""), ("m.py", SRC)):
    with open(os.path.join(tmp, "pkg", name), "w") as fh:
        fh.write(text)
sys.path.insert(0, tmp)
from pkg import m  # noqa: E402

vr.start({"pkg/m.py": ["__init__", "grow", "half", "check", "guarded",
                       "recovers", "through_finally", "count"]})
vr._test[0] = "t1"
b = m.Box(3)
b.grow()
m.half(7)
for f in (m.check, m.through_finally):
    try:
        f(-1)
    except ValueError:
        pass
m.guarded(4)
m.recovers(-1)
list(m.count(2))
m.untraced(1)
data = vr.stop()

by = {}
for c in data["calls"]:
    by.setdefault(c["f"].split(":")[1], []).append(c)
assert "untraced" not in by, by
assert all(c["t"] == "t1" for c in data["calls"])

# a method that returns None shows its effect on `self`, with no address
grow = by["grow"][0]
assert grow["in"] == [["self", "Box([('n', 3)])"]], grow
assert grow["out"] == [["self", "Box([('n', 4)])"]], grow
assert grow["r"] == "None" and grow["e"] is None, grow

half = by["half"]
assert [h["r"] for h in half] == ["3", "2"], half      # direct, then via guarded
assert half[0]["in"] == [["x", "7"]], half

# raising, directly and through a finally block
for c in by["check"][:1] + by["through_finally"]:
    assert c["r"] is None and c["e"].startswith("ValueError(") and "negative" in c["e"], c

# a return inside try/finally, and an exception caught with `as`, are returns
assert by["guarded"][0]["r"] == "2" and by["guarded"][0]["e"] is None, by["guarded"]
assert by["recovers"][0]["r"] == "'fallback'" and by["recovers"][0]["e"] is None

# each resumption of a generator is a call; the last one returns None
assert [c["r"] for c in by["count"]] == ["0", "1", "None"], by["count"]

counts = {f.split(":")[1]: n for t, f, n in data["counts"]}
assert counts["half"] == 2 and counts["check"] == 3, counts
assert vr.snap(object()) == "<object object at 0x?>", vr.snap(object())
assert len(vr.snap("x" * 1000)) == vr.WIDTH

# past KEEP a call is only counted, so its values are never snapped
reprs = [0]


class Costly:
    def __floordiv__(self, k):
        return 0

    def __repr__(self):
        reprs[0] += 1
        return "Costly"


vr.start({"pkg/m.py": ["half"]})
vr._test[0] = "t2"
for _ in range(vr.KEEP + 10):
    m.half(Costly())
data = vr.stop()
assert len([c for c in data["calls"] if c["t"] == "t2"]) == vr.KEEP
assert ["t2", "pkg/m.py:half", vr.KEEP + 10] in data["counts"], data["counts"]
assert reprs[0] == 2 * vr.KEEP, reprs     # entry and exit of each kept call

# a server a test left running is killed at the end, or the run never exits
import multiprocessing  # noqa: E402
import time  # noqa: E402
server = multiprocessing.Process(target=time.sleep, args=(3600,))
server.start()
# a daemon (a Pool worker) is multiprocessing's to end; killing one hangs the exit
worker = multiprocessing.Process(target=time.sleep, args=(3600,), daemon=True)
worker.start()
vr.start({})
vr.pytest_unconfigure(None)
server.join(10)
assert not server.is_alive()
assert worker.is_alive()
worker.terminate()
worker.join(10)

# a child that is gone by the time it is killed does not abort the rest
gone = multiprocessing.Process(target=int)
gone.start()
gone.join()
listed = multiprocessing.active_children
multiprocessing.active_children = lambda: [gone]
vr.start({})
vr.pytest_unconfigure(None)
multiprocessing.active_children = listed

print("ok", sys.version.split()[0])
