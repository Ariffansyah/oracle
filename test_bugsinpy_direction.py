"""Replaying a fix backwards, and the check that it is read the right way round.

    python test_bugsinpy_direction.py

The reversed diff is checked by git itself: applied to the fixed file it must
give back the buggy one, byte for byte.
"""
import pathlib
import subprocess
import sys
import tempfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))

from bench.eval_bugsinpy_arms import (reverse_diff, without_message,
                                      wrong_direction)

BUGGY = "def total(xs):\n    s = 0\n    for i in range(len(xs) - 1):\n        s += xs[i]\n    return s\n"
FIXED = "def total(xs):\n    s = 0\n    for i in range(len(xs)):\n        s += xs[i]\n    return s\n"


def git_diff(old: str, new: str, d: pathlib.Path) -> str:
    (d / "a").mkdir()
    (d / "b").mkdir()
    (d / "a" / "m.py").write_text(old)
    (d / "b" / "m.py").write_text(new)
    out = subprocess.run(["git", "diff", "--no-index", "a/m.py", "b/m.py"],
                         cwd=d, capture_output=True, text=True).stdout
    return out


with tempfile.TemporaryDirectory() as tmp:
    d = pathlib.Path(tmp)
    fix = git_diff(BUGGY, FIXED, d)
    rev = reverse_diff(fix)
    # the fixed file, with the reversed diff applied, is the buggy file again
    work = d / "w"
    work.mkdir()
    (work / "m.py").write_text(FIXED)
    (d / "rev.patch").write_text(rev)
    r = subprocess.run(["git", "apply", "-p2", str(d / "rev.patch")], cwd=work,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert (work / "m.py").read_text() == BUGGY

    # the fix removes `- 1`; its reversal must add it
    assert "-    for i in range(len(xs)):" in rev
    assert "+    for i in range(len(xs) - 1):" in rev
    # removals still come before additions inside a hunk
    assert rev.index("-    for i") < rev.index("+    for i")

# a new file, reversed, is a deleted file
NEW = ("diff --git a/n.py b/n.py\nnew file mode 100644\nindex 0000000..e69de29\n"
       "--- /dev/null\n+++ b/n.py\n@@ -0,0 +1 @@\n+x = 1\n")
r = reverse_diff(NEW)
assert "deleted file mode 100644" in r
assert "--- a/n.py\n+++ /dev/null" in r
assert "@@ -1 +0,0 @@\n-x = 1" in r

# a removed line that itself starts with "--" is content, not a header
TRICKY = ("diff --git a/s.sql b/s.sql\n--- a/s.sql\n+++ b/s.sql\n"
          "@@ -1,2 +1,1 @@\n--- a comment\n keep\n")
assert "+-- a comment" in reverse_diff(TRICKY)

# --- without_message ---------------------------------------------------------
USER = "## Commit\nfix `tenumerate(start)`\n\n## Changes\n```diff\n+x\n```"
assert without_message(USER) == "## Changes\n```diff\n+x\n```"
assert without_message("## Changes\nonly") == "## Changes\nonly"

# --- wrong_direction: one sentence of each kind, in each direction ------------
FIXES = "The `start` argument was moved, which fixes the TypeError."
BREAKS = "Passing `start` to the constructor introduces a TypeError."
BOTH = "This fixes a regression where the call raised a TypeError."
NEITHER = "The `start` argument moved from enumerate to the constructor."
assert not wrong_direction(FIXES, "fix")
assert wrong_direction(FIXES, "introduce")
assert wrong_direction(BREAKS, "fix")
assert not wrong_direction(BREAKS, "introduce")
# httpie-2 on the reversed commit: no fix verb, but the failure is in the past
PAST = ("The change sets `max_redirects` to `args.max_redirects`, which previously "
        "caused the test to fail with `AssertionError: assert 0 == 6`.")
assert wrong_direction(PAST, "introduce")
assert not wrong_direction(PAST, "fix")
# "previously" alone describes old behaviour, which a breakage also does
assert not wrong_direction("It previously returned 6 and now returns 0, so the "
                           "test now fails.", "introduce")
# a sentence that commits to no single direction is not counted either way
for s in (BOTH, NEITHER):
    assert not wrong_direction(s, "fix") and not wrong_direction(s, "introduce")

print("ok")
