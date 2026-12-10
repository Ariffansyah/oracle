"""The noise filter and the (a)/(a+) verdicts on three hand-made runs.

    python test_value_diff.py
"""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.value_diff import compare  # noqa: E402


def call(t, f, i, r, e=None, args="1"):
    return {"t": t, "f": f, "i": i, "in": [["x", args]], "out": [["x", args]],
            "r": r, "e": e}


def junit(states):
    cases = "".join(
        f'<testcase classname="tests.m" name="{n}">'
        + {"pass": "", "fail": "<failure/>", "skip": "<skipped/>"}[s]
        + "</testcase>" for n, s in states.items())
    return f"<testsuite>{cases}</testsuite>"


def write(d, run, calls, counts, states):
    (d / f"{run}.rec.json").write_text(json.dumps({"calls": calls, "counts": counts}))
    (d / f"{run}.xml").write_text(junit(states))


d = pathlib.Path(tempfile.mkdtemp())
steady = [call("t1", "m.py:half", 0, "3")]


def upd(self_, x):
    return {"t": "t1", "f": "m.py:upd", "i": 0, "in": [["self", self_], ["x", x]],
            "out": [["self", self_], ["x", x]], "r": "None", "e": None}


write(d, "parent1",
      steady + [call("t1", "m.py:now", 0, "1700000001"), call("t4", "m.py:h", 0, "x"),
                upd("S(t=1)", "1")],
      [["t1", "m.py:half", 1], ["t1", "m.py:now", 1], ["t1", "m.py:upd", 1],
       ["t2", "m.py:f", 2], ["t3", "m.py:g", 1], ["t4", "m.py:h", 1]],
      {"a": "pass", "b": "pass", "c": "pass"})
write(d, "parent2",
      steady + [call("t1", "m.py:now", 0, "1700000002"), upd("S(t=2)", "1")],
      [["t1", "m.py:half", 1], ["t1", "m.py:now", 1], ["t1", "m.py:upd", 1],
       ["t2", "m.py:f", 2], ["t3", "m.py:g", 2], ["t4", "m.py:h", 1]],
      {"a": "pass", "b": "fail", "c": "pass"})
write(d, "child",
      [call("t1", "m.py:half", 0, "4"), call("t1", "m.py:now", 0, "1700000003"),
       call("t4", "m.py:h", 0, "y"), upd("S(t=3)", "2")],
      [["t1", "m.py:half", 1], ["t1", "m.py:now", 1], ["t1", "m.py:upd", 1],
       ["t2", "m.py:f", 3], ["t3", "m.py:g", 5], ["t4", "m.py:h", 1]],
      {"a": "fail", "b": "fail", "c": "pass"})

v = compare(d)
assert v["status"] == "ran", v
# (a): only the test that passed on both parent runs; `b` is flaky
assert v["broken_tests"] == ["tests.m::a"] and v["a_catch"], v
assert v["flaky_tests"] == ["tests.m::b"], v
# (a+): the changed return value and the changed call count survive the filter;
# and so does an argument that changed beside a noisy `self`; the timestamp,
# the unsteady count, the call one parent run missed and `self` do not
got = {(c["func"], c["field"], c["arg"] if "arg" in c else None) for c in v["changes"]}
assert got == {("m.py:half", "r", None), ("m.py:f", "calls", None),
               ("m.py:upd", "in", "x"), ("m.py:upd", "out", "x")}, v["changes"]
assert v["aplus_catch"] and v["n_changes"] == 4, v
# g's count, h's lone call, now's return value, upd's self on entry and exit
assert v["masked"] == 5, v

# a run that left no report is not a run
(d / "child.xml").unlink()
assert compare(d)["status"] == "no-run"

print("ok")
