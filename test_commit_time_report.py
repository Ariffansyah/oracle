"""The splits in the commit-time report.

    python test_commit_time_report.py
"""
import json
import pathlib
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.commit_time_report import in_files, junit_name, verdict, wilson  # noqa: E402

own = ["tests/test_m.py"]
assert in_files("tests/test_m.py::test_a[x]", own)          # the recorder's name
assert in_files("tests.test_m.TestX::test_a", own)          # JUnit's, in a class
assert not in_files("tests/test_more.py::test_a", own)
assert not in_files("tests.test_more::test_a", own)
assert junit_name("t/test_m.py::TestX::test_a[b::c/d.py]") == "t.test_m.TestX::test_a[b::c/d.py]"
assert junit_name("t/test_m.py::TestX::()::test_a") == "t.test_m.TestX::test_a"
lo, hi = wilson(6, 60)
assert abs(lo - 0.047) < 0.001 and abs(hi - 0.201) < 0.001, (lo, hi)

out = pathlib.Path(tempfile.mkdtemp())


def run(name, value, n_other=1, fails=""):
    call = {"f": "m.py:f", "i": 0, "in": [["x", "1"]], "out": [["x", "1"]], "e": None}
    (out / f"{name}.rec.json").write_text(json.dumps({
        "calls": [{**call, "t": "tests/test_m.py::test_a", "r": value},
                  {**call, "t": "tests/test_o.py::test_b", "r": "same"}],
        "counts": [["tests/test_m.py::test_a", "m.py:f", 1],
                   ["tests/test_o.py::test_b", "m.py:f", n_other]]}))
    (out / f"{name}.xml").write_text(
        '<testsuite><testcase classname="tests.test_m" name="test_a">' + fails + '</testcase>'
        '<testcase classname="tests.test_o" name="test_b"/></testsuite>')


# the changed value shows only in the fix's own file
run("parent1", "1"), run("parent2", "1"), run("child", "2")
assert verdict(out) == {"a": False, "aplus": True, "counts_only": False}
assert not verdict(out, own, False)["aplus"]
assert verdict(out, passing=True)["aplus"]
# the same change, seen by a test that fails on the parent: it pinned the bug
for p in ("parent1", "parent2"):
    run(p, "1", fails="<failure/>")
assert verdict(out)["aplus"] and not verdict(out, passing=True)["aplus"]
run("parent1", "1"), run("parent2", "1")
# the other file sees one more call, and nothing else
run("child", "1", n_other=2)
assert verdict(out, own, False) == {"a": False, "aplus": True, "counts_only": True}
print("ok")
