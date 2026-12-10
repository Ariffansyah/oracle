"""Did the commit change something the existing tests observe? Arms (a) and (a+).

The existing-tests arm of `bench/bugsinpy_run.py` runs the same tests three
times: on the parent twice, then on the child, each with
`bench/value_recorder.py` loaded and a JUnit report. This reads the three runs
and applies the arms as `docs/PREREGISTRATION.md` defines them:

  (a)  a test passes on both parent runs and fails or errors on the child
  (a+) (a), or a recorded call differs between parent and child after the
       noise filter

The noise filter is the second parent run. Anything that differs between the
two parent runs (one argument of a call, its return value or exception, a call
made in only one run, the number of calls a test makes) is left out of the
parent/child comparison.
"""

from __future__ import annotations

import json
import pathlib
import xml.etree.ElementTree as ET

RUNS = ("parent1", "parent2", "child")
SHOWN = 20      # changes kept per bug as evidence


def load(path: pathlib.Path) -> tuple[dict, dict]:
    d = json.loads(path.read_text())
    calls = {(c["t"], c["f"], c["i"]): c for c in d["calls"]}
    counts = {(t, f): n for t, f, n in d["counts"]}
    return calls, counts


def outcomes(path: pathlib.Path) -> dict[str, str]:
    """test -> pass, fail or skip, from a JUnit report."""
    out = {}
    for tc in ET.parse(path).getroot().iter("testcase"):
        tags = {c.tag for c in tc}
        out[f"{tc.get('classname')}::{tc.get('name')}"] = (
            "fail" if tags & {"failure", "error"} else
            "skip" if "skipped" in tags else "pass")
    return out


def broken(p1: dict, p2: dict, child: dict) -> list[str]:
    """Arm (a): tests that pass on both parent runs and fail on the child."""
    return sorted(t for t, s in child.items()
                  if s == "fail" and p1.get(t) == "pass" and p2.get(t) == "pass")


def atoms(call: dict) -> dict:
    """A call as separately comparable values.

    Each argument on entry and on exit, the return value and the exception, so
    that a noisy `self` masks only itself and not the argument that changed.
    """
    out = {("r", ""): call["r"], ("e", ""): call["e"]}
    for side in ("in", "out"):
        out.update(((side, name), v) for name, v in call[side])
    return out


def changes(p1: tuple, p2: tuple, child: tuple) -> tuple[list[dict], int]:
    """Arm (a+): recorded differences that the parent does not show on its own.

    Returns the differences and how many things the noise filter masked.
    """
    (c1, n1), (c2, n2), (cc, nc) = p1, p2, child
    unsteady = {k for k in n1.keys() | n2.keys() if n1.get(k) != n2.get(k)}
    steady_calls = c1.keys() & c2.keys()
    masked = len(unsteady) + len(c1.keys() ^ c2.keys())
    out = []
    for k in sorted(n1.keys() | nc.keys()):
        if k not in unsteady and n1.get(k, 0) != nc.get(k, 0):
            out.append({"test": k[0], "func": k[1], "field": "calls",
                        "parent": n1.get(k, 0), "child": nc.get(k, 0)})
    for k in sorted(steady_calls & cc.keys()):
        a1, a2, ac = atoms(c1[k]), atoms(c2[k]), atoms(cc[k])
        for at in sorted(a1.keys() | ac.keys()):
            if a1.get(at) != a2.get(at):
                masked += 1
            elif a1.get(at) != ac.get(at):
                change = {"test": k[0], "func": k[1], "call": k[2],
                          "field": at[0], "arg": at[1] or None,
                          "parent": a1.get(at), "child": ac.get(at)}
                if at[0] in ("r", "e"):
                    change["args"] = c1[k]["in"]
                out.append(change)
    return out, masked


def compare(outdir: pathlib.Path) -> dict:
    missing = [r for r in RUNS if not (outdir / f"{r}.xml").exists()
               or not (outdir / f"{r}.rec.json").exists()]
    if missing:
        return {"status": "no-run",
                "detail": f"no test report or recording from {', '.join(missing)}"}
    res = {r: outcomes(outdir / f"{r}.xml") for r in RUNS}
    if not all(res.values()):
        return {"status": "no-run", "detail": "a run collected no tests"}
    recs = {r: load(outdir / f"{r}.rec.json") for r in RUNS}
    tests = broken(res["parent1"], res["parent2"], res["child"])
    diffs, masked = changes(recs["parent1"], recs["parent2"], recs["child"])
    p1, p2 = res["parent1"], res["parent2"]
    return {
        "status": "ran",
        "a_catch": bool(tests),
        "aplus_catch": bool(tests) or bool(diffs),
        "broken_tests": tests[:SHOWN],
        "n_changes": len(diffs),
        "changes": diffs[:SHOWN],
        "masked": masked,
        "flaky_tests": sorted(t for t in p1 if p2.get(t) not in (None, p1[t]))[:SHOWN],
        "n_tests": len(p1),
        "n_recorded_calls": sum(recs["parent1"][1].values()),
    }
