"""Which BugsInPy bugs could the project's EXISTING tests have reached?

A JIT reviewer runs at commit time, when the test the fix will add does not exist
yet. If a test that did exist calls the changed function, recording that
function's values while the suite runs (parent against child) can show the
behaviour change even though every assertion passes. If none does, ORACLE has
to write the call itself.

This is the static upper bound on the first route. For each bug it finds the
functions the fix changed, at the buggy commit, and searches the test files
that existed at that commit for their names. A name in a test file is not a
call that reaches the bug -- `get` and `run` are in everything -- so read the
count as "at most", and the per-bug names as the place to check.

    python bench/existing_test_reach.py
    python bench/existing_test_reach.py --out data/bugsinpy_existing_reach.json
"""

from __future__ import annotations

import argparse
import ast
import json
import pathlib
import re
import sys
import warnings

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.bugsinpy_gate import git  # noqa: E402

REPOS = ROOT / "data" / "bugsinpy" / "repos"
PILOT = {"tqdm", "thefuck", "PySnooper", "cookiecutter", "luigi"}


def changed_old_lines(diff: str) -> dict[str, set[int]]:
    """Old-file line numbers each file's hunks touch.

    A removed line counts as itself. An added line has no old number, so it
    counts as the old line just above it, which is inside the same function
    whenever the addition is.
    """
    out: dict[str, set[int]] = {}
    path, old = None, 0
    for line in diff.split("\n"):
        if line.startswith("--- "):
            path = line[6:] if line.startswith("--- a/") else None
        elif line.startswith("@@"):
            m = re.match(r"@@ -(\d+)", line)
            old = int(m.group(1)) if m else 0
        elif path is None or line.startswith("+++ "):
            continue
        elif line.startswith("-"):
            out.setdefault(path, set()).add(old)
            old += 1
        elif line.startswith("+"):
            out.setdefault(path, set()).add(max(old - 1, 1))
        elif line.startswith(" "):
            old += 1
    return out


def enclosing_names(source: str, lines: set[int], raw: bool = False) -> set[str]:
    """The name a test would call to reach each changed line.

    The innermost function around the line; for a dunder method, its class,
    since a test reaches `__init__` by constructing the object. A line outside
    every function is module-level, reached by importing the module. `raw`
    keeps the function's own name, which is what a recorder sees at run time.
    """
    with warnings.catch_warnings():
        # the projects' own 2020 regexes are not raw strings
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source)
    spans = []

    def walk(node, cls):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                spans.append((child.lineno, child.end_lineno, child.name, None))
                walk(child, child.name)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                spans.append((child.lineno, child.end_lineno, child.name, cls))
                walk(child, cls)
            else:
                walk(child, cls)

    walk(tree, None)
    names = set()
    for ln in lines:
        inside = [s for s in spans if s[0] <= ln <= s[1]]
        if not inside:
            names.add("<module>")
            continue
        _, _, name, cls = max(inside, key=lambda s: s[0])
        names.add(cls if name.startswith("__") and cls and not raw else name)
    return names


def is_test(path: str) -> bool:
    p = pathlib.PurePosixPath(path)
    return bool({"test", "tests"} & set(p.parts[:-1]) or p.name.startswith("test_")
                or p.stem.endswith("_test"))


def reach(row: dict, cap: int | None = 50) -> dict:
    repo = REPOS / row["project"]
    buggy, fixed = row["buggy_commit"], row["fixed_commit"]
    diff = git(["diff", buggy, fixed, "--", *row["patch_files"]], repo)
    names: set[str] = set()
    modules: set[str] = set()
    stems: set[str] = set()
    unparsed = []
    for path, lines in changed_old_lines(diff).items():
        # A fix that also edits a test file: that edit is the test, not the bug.
        if is_test(path):
            continue
        try:
            found = enclosing_names(git(["show", f"{buggy}:{path}"], repo), lines)
        except SyntaxError:
            unparsed.append(path)
            continue
        stems.add(pathlib.PurePosixPath(path).stem)
        if "<module>" in found:
            found.discard("<module>")
            modules.add(pathlib.PurePosixPath(path).stem)
        names |= found
    files = grep_tests(repo, buggy, sorted(names | modules))
    # thefuck has a `match` in every rule module, so the name alone hits every
    # rule's tests. The strict count also wants the changed module named in
    # the same file; it undercounts code reached through an object
    # (`df.loc[...]` never says "indexing"), so the truth is between the two.
    strict = sorted(set(files) & set(grep_tests(repo, buggy, sorted(stems), files)))
    return {"id": row["id"], "project": row["project"], "names": sorted(names),
            "modules": sorted(modules), "unparsed": unparsed,
            "test_files": files[:cap], "n_test_files": len(files),
            "strict_files": strict[:cap], "n_strict_files": len(strict)}


def scope(row: dict) -> tuple[list[str], dict[str, list[str]]]:
    """What the existing-tests arm runs, and which functions it records.

    The tests are every file `reach` finds, not the first 50 it stores, plus
    the fix's own test module as it was before the fix, if it existed. The
    functions are taken from both sides of the fix, so a function the fix adds
    or renames is recorded on the side where it exists.
    """
    repo = REPOS / row["project"]
    buggy, fixed = row["buggy_commit"], row["fixed_commit"]
    own = [t for t in row["test_file"].split(";") if t.strip()
           and git(["cat-file", "-t", f"{buggy}:{t}"], repo).strip() == "blob"]
    tests = sorted(set(reach(row, cap=None)["test_files"]) | set(own))
    targets: dict[str, set[str]] = {}
    for a, b in ((buggy, fixed), (fixed, buggy)):
        diff = git(["diff", a, b, "--", *row["patch_files"]], repo)
        for path, lines in changed_old_lines(diff).items():
            if is_test(path):
                continue
            try:
                found = enclosing_names(git(["show", f"{a}:{path}"], repo), lines,
                                        raw=True)
            except SyntaxError:
                continue
            found.discard("<module>")
            if found:
                targets.setdefault(path, set()).update(found)
    return tests, {p: sorted(n) for p, n in sorted(targets.items())}


def grep_tests(repo: pathlib.Path, rev: str, terms: list[str],
               within: list[str] | None = None) -> list[str]:
    """Test files at `rev` naming any of `terms` as a whole word."""
    if not terms or within == []:
        return []
    args = ["grep", "-l", "-w", "-F"]
    for t in terms:
        args += ["-e", t]
    out = git(args + [rev, "--", *(within or ["*test*"])], repo)
    return sorted({l.split(":", 1)[1] for l in out.splitlines() if l.endswith(".py")})


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=pathlib.Path,
                    default=ROOT / "data" / "bugsinpy_rows_v2.jsonl")
    ap.add_argument("--out", type=pathlib.Path)
    args = ap.parse_args()

    rows = [json.loads(l) for l in open(args.rows)]
    results = []
    for i, r in enumerate(rows, 1):
        results.append(reach(r))
        if i % 50 == 0:
            print(f"  {i}/{len(rows)}", flush=True)

    def summary(label, rs):
        hit = sum(r["n_test_files"] > 0 for r in rs)
        strict = sum(r["n_strict_files"] > 0 for r in rs)
        bad = sum(bool(r["unparsed"]) for r in rs)
        print(f"  {label:<16} name only {hit}/{len(rs)}   name + module "
              f"{strict}/{len(rs)}   ({bad} with an unparsable file)")

    print("\n  bugs with an existing test file naming a changed function:")
    summary("all rows", results)
    summary("pilot projects", [r for r in results if r["project"] in PILOT])
    if args.out:
        args.out.write_text(json.dumps(results, indent=1))
        print(f"  wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
