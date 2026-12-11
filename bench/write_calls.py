"""Arm (b): a model writes calls to the functions a commit changed.

Pynguin cannot run in most of the pinned environments (0.17.0, the last
release for 3.8, and 44 of the 79 pilot bugs are on 3.6 or 3.7), and where it
does run it misses inputs the diff makes obvious. So a model writes the calls.

It writes calls, not assertions: `bench/value_recorder.py` records what each
call does on the parent and on the child, and the difference is the oracle.
The model sees the commit under review (the fix reversed) and the changed
functions' source after it. It never sees the hidden test, the fix's test
diff or the commit message, and each file is checked for lines copied from
the hidden test, since a model trained on GitHub may have seen the fix.

    python bench/write_calls.py --ids tornado-14,youtube-dl-26
    python bench/bugsinpy_run.py --arm generated --ids tornado-14,youtube-dl-26

Needs GROQ_API_KEY (or GROQ_API_KEY1..6) in the environment.
"""

from __future__ import annotations

import argparse
import ast
import json
import pathlib
import sys
import warnings

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from bench.bugsinpy_gate import git  # noqa: E402
from bench.existing_test_reach import REPOS, is_test, scope  # noqa: E402
from oracle_reviewer.jsonio import first_json  # noqa: E402

MANIFEST = ROOT / "data" / "bugsinpy_manifest.jsonl"
OUT = ROOT / "data" / "bugsinpy_generated"
MAX_CHARS = 12000

SYSTEM = """You write test calls for one commit in a Python project.

The calls are run twice, on the code before the commit and on the code after
it, and every argument, return value and exception of the changed functions is
recorded. A difference between the two runs shows the developer what the
commit changed. You do not write assertions; the recording is the check.

Write one pytest file that calls each changed function with inputs that
execute the lines the commit changed. Prefer the inputs the diff itself
points to: the values on both sides of a changed condition, the arguments a
new branch reads, the edge a changed regex or slice touches.

Rules:
- one call (with its setup) per test function, so one exception does not stop
  the other calls
- import the project's modules by their dotted path; use only the standard
  library and the project
- no pytest fixtures, no network, no sleeping, no subprocesses; stop or close
  anything you start; every test must finish within a second
- the file must run on the Python version given

Answer with one JSON object: {"test_file": "<the whole file>"}"""


def module_of(path: str) -> str:
    return path[:-3].replace("/", ".").removesuffix(".__init__")


def function_source(source: str, names: set[str]) -> list[str]:
    """Each named function's source, labelled with its class if it has one."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        tree = ast.parse(source)
    lines = source.split("\n")
    out = []

    def walk(node, cls):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                walk(child, child.name)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if child.name in names:
                    start = min([d.lineno for d in child.decorator_list] + [child.lineno])
                    body = "\n".join(lines[start - 1:child.end_lineno])
                    out.append((f"# in class {cls}\n" if cls else "") + body)
                walk(child, cls)

    walk(tree, None)
    return out


def prompt(row: dict) -> str:
    """The commit under review is the fix reversed: parent fixed, child buggy."""
    repo = REPOS / row["project"]
    buggy, fixed = row["buggy_commit"], row["fixed_commit"]
    src = [f for f in row["patch_files"] if not is_test(f)]
    diff = git(["diff", fixed, buggy, "--", *src], repo)
    _, targets = scope(row)
    parts = [f"Python {row['python_version']}.", "",
             "## The commit", "```diff", diff.strip(), "```", ""]
    for path, names in targets.items():
        after = git(["show", f"{buggy}:{path}"], repo)
        fns = function_source(after, set(names)) if after else []
        if fns:
            parts += [f"## Changed functions in `{module_of(path)}`, after the commit",
                      "```python", "\n\n".join(fns), "```", ""]
    text = "\n".join(parts)
    return text[:MAX_CHARS] + ("\n...(truncated)" if len(text) > MAX_CHARS else "")


def copied_lines(test_file: str, hidden: str) -> list[str]:
    """Lines of the generated file that appear verbatim in the hidden test."""
    seen = {l.strip() for l in hidden.split("\n") if len(l.strip()) > 20}
    return [l.strip() for l in test_file.split("\n") if l.strip() in seen]


def write(row: dict, provider, model: str, out: pathlib.Path) -> dict:
    from corpus.label import ask

    user = prompt(row)
    meta = {"id": row["id"], "provider": provider.name, "model": model}
    test_file = ""
    for attempt in range(2):
        try:
            raw = ask(provider, model, SYSTEM, user, temperature=0.0, timeout=120)
        except RuntimeError as e:
            # no file is a miss for (b); it must not stop the other bugs
            meta["error"] = str(e)[:300]
            break
        test_file = str((first_json(raw) or {}).get("test_file") or "")
        try:
            ast.parse(test_file)
            break
        except SyntaxError as e:
            meta[f"syntax_error_{attempt}"] = str(e)[:200]
            test_file = ""
    repo = REPOS / row["project"]
    hidden = "\n".join(git(["show", f"{row['fixed_commit']}:{t}"], repo)
                       for t in row["test_file"].split(";") if t.strip())
    meta.update(n_tests=test_file.count("\ndef test_"),
                copied_from_hidden_test=copied_lines(test_file, hidden),
                prompt_chars=len(user))
    d = out / row["id"]
    d.mkdir(parents=True, exist_ok=True)
    if test_file:
        (d / "test_oracle_calls.py").write_text(test_file)
    (d / "meta.json").write_text(json.dumps(meta, indent=1))
    return meta


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", required=True)
    ap.add_argument("--provider", default="groq")
    ap.add_argument("--model", default="openai/gpt-oss-120b")
    ap.add_argument("--out", type=pathlib.Path, default=OUT)
    ap.add_argument("--show-prompt", action="store_true",
                    help="print the prompts and call nothing")
    args = ap.parse_args()

    from corpus.label import PROVIDERS

    want = {s.strip() for s in args.ids.split(",") if s.strip()}
    rows = [r for r in map(json.loads, open(MANIFEST)) if r["id"] in want]
    for r in rows:
        if args.show_prompt:
            print(f"===== {r['id']}\n{prompt(r)}")
            continue
        done = args.out / r["id"] / "meta.json"
        if done.exists() and "error" not in json.loads(done.read_text()):
            continue
        m = write(r, PROVIDERS[args.provider], args.model, args.out)
        print(f"  {r['id']:<20} {m['n_tests']} tests, "
              f"{len(m['copied_from_hidden_test'])} lines copied from the hidden test"
              + (f", FAILED: {m['error'][:80]}" if "error" in m else ""), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
