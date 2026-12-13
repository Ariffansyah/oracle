"""Arms (a), (a+) and (b) over every bug, with the checks a reviewer will ask for.

    python bench/commit_time_report.py

The verdicts are the ones `bench/bugsinpy_run.py` stored, as
`docs/PREREGISTRATION.md` defines them. The splits are recomputed from the
recordings, since a stored row keeps only its first 20 changes:

- (a+) from the tests that pass on the parent. A test that asserts the buggy
  behaviour fails on the fixed parent, and a project whose tests pass has none.
- (a+) without the fix's own test file, the stricter cut: it also drops the old
  tests of the same module that were right.
- each arm without the bugs whose only difference is a number of calls, which a
  function the fix adds or deletes gives by construction.
- (b) without the files that share a line with the hidden test.

A row can say `ran` and hold no recording (keras under xdist did), so the first
table counts the recorded calls per project. Read it before the rates.
"""

from __future__ import annotations

import collections
import json
import math
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.value_diff import RUNS, broken, changes, load, outcomes  # noqa: E402

DATA = ROOT / "data"
OUT = {"existing": DATA / "bugsinpy" / "out_existing",
       "generated": DATA / "bugsinpy" / "out_generated"}
MEASURED = {"ran", "no-tests"}      # no test to run is a miss, not a skip
IMPORT = re.compile(r"(from\s+\S+\s+import|import)\s")
# BugsInPy rows that are not bugs, left out of every arm
EXCLUDED = {"keras-12": "buggy and fixed commits are the same, empty patch"}


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if not n:
        return 0.0, 1.0
    p, d = k / n, 1 + z * z / n
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    mid = (p + z * z / (2 * n)) / d
    return mid - half, mid + half


def in_files(test: str, files: list[str]) -> bool:
    """Is this test, named by the recorder or by JUnit, from one of `files`?"""
    head = test.split("::")[0]
    for f in files:
        module = f[:-3].replace("/", ".")
        if head == f or head == module or head.startswith(module + "."):
            return True
    return False


def junit_name(nodeid: str) -> str:
    """The recorder's name for a test, as JUnit's `classname::name`."""
    path, bracket, params = nodeid.partition("[")
    parts = [p for p in path.split("::") if p != "()"]
    parts[0] = re.sub(r"\.py$", "", parts[0].replace("/", "."))
    return ".".join(parts[:-1]) + "::" + parts[-1] + bracket + params


def verdict(outdir: pathlib.Path, skip: list[str] = (), only: bool = False,
            passing: bool = False) -> dict:
    """The two verdicts again, leaving out some of the tests.

    `skip` names test files to leave out, and `only` says those are all there
    were: calls recorded while no test ran (imports, collection) then belong to
    them as well. `passing` keeps the tests that pass on both parent runs.
    """
    full = [outcomes(outdir / f"{r}.xml") for r in RUNS]

    def keep(test: str) -> bool:
        if test == "":
            return not only
        name = test if test in full[0] else junit_name(test)
        return not in_files(test, skip) and not (
            passing and not full[0].get(name) == full[1].get(name) == "pass")

    res = [{t: s for t, s in run.items() if keep(t)} for run in full]
    recs = []
    for r in RUNS:
        calls, counts = load(outdir / f"{r}.rec.json")
        recs.append(({k: v for k, v in calls.items() if keep(k[0])},
                     {k: v for k, v in counts.items() if keep(k[0])}))
    tests, (diffs, _) = broken(*res), changes(*recs)
    return {"a": bool(tests), "aplus": bool(tests or diffs),
            "counts_only": bool(diffs) and not tests
            and all(d["field"] == "calls" for d in diffs)}


def rows_of(arm: str) -> dict[str, dict]:
    with open(DATA / f"bugsinpy_{arm}.jsonl") as fh:
        return {r["id"]: r for r in map(json.loads, fh)}


def line(label: str, caught: set[str], of: set[str]) -> None:
    k, n = len(caught & of), len(of)
    lo, hi = wilson(k, n)
    print(f"  {label:<46}{k:>4}/{n:<4}{100 * k / max(n, 1):5.1f}%"
          f"   [{100 * lo:.1f}, {100 * hi:.1f}]")


def main() -> int:
    with open(DATA / "bugsinpy_rows_v2.jsonl") as fh:
        source = {r["id"]: r for r in map(json.loads, fh) if r["id"] not in EXCLUDED}
    for i, why in EXCLUDED.items():
        print(f"excluded {i}: {why}")
    rows ={arm: {i: r for i, r in rows_of(arm).items() if i in source}
            for arm in OUT}

    for arm, got in rows.items():
        print(f"\n{arm}: {len(got)} of {len(source)} bugs")
        if len(got) < len(source):
            print("  NOT FINISHED: the rates below are not results yet")
        by = collections.defaultdict(list)
        for r in got.values():
            by[r["project"]].append(r)
        for project, rs in sorted(by.items()):
            ran = [r for r in rs if r["status"] == "ran"]
            empty = sum(not r["n_recorded_calls"] for r in ran)
            other = collections.Counter(r["status"] for r in rs if r["status"] != "ran")
            print(f"  {project:<14} ran {len(ran):>3}, {empty:>3} with no recorded call"
                  + (f", {dict(other)}" if other else "")
                  + ("   <-- CHECK THE HARNESS" if len(ran) > 2 and empty == len(ran)
                     else ""))

    ex = {i: r for i, r in rows["existing"].items() if r["status"] in MEASURED}
    gen = {i: r for i, r in rows["generated"].items() if r["status"] in MEASURED}
    own_free, green, counts_only, b_counts_only = set(), set(), set(), set()
    for i, r in ex.items():
        if r["status"] != "ran" or not r["aplus_catch"]:
            continue
        own = [t for t in source[i]["test_file"].split(";") if t.strip()]
        if verdict(OUT["existing"] / i)["counts_only"]:
            counts_only.add(i)
        if verdict(OUT["existing"] / i, passing=True)["aplus"]:
            green.add(i)
        if verdict(OUT["existing"] / i, own, set(r["test_files"]) <= set(own))["aplus"]:
            own_free.add(i)
    for i, r in gen.items():
        if r["status"] == "ran" and r["aplus_catch"] \
                and verdict(OUT["generated"] / i)["counts_only"]:
            b_counts_only.add(i)

    a = {i for i, r in ex.items() if r["a_catch"]}
    aplus = {i for i, r in ex.items() if r["aplus_catch"]}
    # (b) reads the recording only, but a generated test that breaks is one too
    b = {i for i, r in gen.items() if r["aplus_catch"]}
    missed = set(ex) - a
    both = missed & set(gen)
    copied = {i: json.loads((DATA / "bugsinpy_generated" / i / "meta.json")
                            .read_text())["copied_from_hidden_test"] for i in gen}
    any_line = {i for i, c in copied.items() if c}
    code_line = {i for i, c in copied.items() if any(not IMPORT.match(x) for x in c)}

    print("\nall measured bugs")
    line("(a)  a test fails, what CI sees", a, set(ex))
    print("\nbugs (a) misses")
    line("(a+) existing tests, values recorded", aplus, missed)
    line("     from tests that pass on the parent", green, missed)
    line("     without the fix's own test file", own_free, missed)
    line("     without call-count-only catches", aplus - counts_only, missed)
    line("(b)  generated calls", b, both)
    line("     without call-count-only catches", b - b_counts_only, both)
    line("     bugs sharing no code line with the hidden test", b, both - code_line)
    line("     bugs sharing no line at all", b, both - any_line)
    line("(a+) or (b)", aplus | b, both)
    for arm, got in rows.items():
        skipped = sorted(i for i, r in got.items() if r["status"] not in MEASURED)
        print(f"\nskipped in {arm}: {skipped}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
